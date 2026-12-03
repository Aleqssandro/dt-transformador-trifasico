import argparse, json, logging, os, shutil, subprocess, tempfile, time, uuid
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image
from .paths import ROOT, MODEL, STATE, RUNTIME, RUNS, PUBLISHED
from .measurements import measurements, densities

def atomic_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf8',dir=path.parent,delete=False) as f:
        tmp = Path(f.name)
        json.dump(data,f,allow_nan=False,ensure_ascii=False)
    try: os.replace(tmp,path)
    finally: tmp.unlink(missing_ok=True)

def execute(command, cwd, log, timeout):
    with log.open('w',encoding='utf8') as f:
        subprocess.run(command,cwd=cwd,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=timeout)

def publish(data, png, mode):
    PUBLISHED.mkdir(parents=True,exist_ok=True)
    with Image.open(png) as im: im.verify()
    token = uuid.uuid4().hex
    target = PUBLISHED / (token+'.png')
    shutil.copy2(png,target)
    snapshot = dict(data, image_id=token, mode=mode, timestamp=datetime.now(timezone.utc).isoformat())
    atomic_json(RUNTIME/'latest.json',snapshot)
    return snapshot

def simulate(data, args, run):
    row=data['case']; work=run/str(row); work.mkdir()
    for name in ('Mesh_Trafo','materials'): shutil.copytree(MODEL/name,work/name)
    shutil.copy2(MODEL/'case_trifasico_steady.sif',work/'case_trifasico_steady.sif')
    results=work/'Results'; results.mkdir()
    j=densities(data['corrente'])
    (work/'trafo_params.dat').write_text(''.join(f'$ J_{k} = {v:.16g}\n' for k,v in j.items())+f'$ vtu_name = "case_{row}.vtu"\n')
    execute([args.elmer,'case_trifasico_steady.sif'],work,work/'elmer.log',args.timeout)
    vtu=results/f'case_{row}_t0001.vtu'
    if not vtu.is_file() or not vtu.stat().st_size: raise RuntimeError(f'VTU ausente: {vtu}')
    png=results/f'simu_{row}.png'
    execute([args.pvpython,str(ROOT/'visualization/render.py'),str(STATE),str(vtu),str(png)],work,work/'paraview.log',args.timeout)
    publish(dict(data,densidade_corrente=j),png,'simulation')

def main():
    parser=argparse.ArgumentParser(description='Digital twin: processamento histórico BT')
    parser.add_argument('--first',type=int,default=10); parser.add_argument('--last',type=int,default=10)
    parser.add_argument('--elmer',default=os.getenv('ELMER_SOLVER','ElmerSolver'))
    parser.add_argument('--pvpython',default=os.getenv('PV_PYTHON','pvpython'))
    parser.add_argument('--timeout',type=float,default=600); parser.add_argument('--interval',type=float,default=0)
    parser.add_argument('--replay',type=Path,help='Pasta de PNGs simu_<linha>.png previamente validados')
    args=parser.parse_args(); logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
    if args.timeout<=0 or args.interval<0: parser.error('Timeout/intervalo inválido')
    if not args.replay:
        for name in ('elmer','pvpython'):
            value=shutil.which(getattr(args,name))
            if not value: parser.error(f'Executável não encontrado: {getattr(args,name)}')
            setattr(args,name,str(Path(value).resolve()))
    RUNTIME.mkdir(exist_ok=True); lock=RUNTIME/'worker.lock'
    try: lock.mkdir()
    except FileExistsError: parser.error('Worker ativo ou lock residual; verifique antes de remover runtime/worker.lock')
    try:
        run=RUNS/uuid.uuid4().hex; run.mkdir(parents=True)
        for data in measurements(args.first,args.last):
            atomic_json(RUNTIME/'status.json',{'state':'processing','case':data['case']})
            logging.info('Caso %s',data['case'])
            if args.replay: publish(data,args.replay.resolve()/f"simu_{data['case']}.png",'replay')
            else: simulate(data,args,run)
            atomic_json(RUNTIME/'status.json',{'state':'ready','case':data['case']})
            time.sleep(args.interval)
    except BaseException:
        atomic_json(RUNTIME/'status.json',{'state':'error','message':'Processamento interrompido; consulte os logs.'})
        raise
    finally: lock.rmdir()

if __name__=='__main__': main()
