import json, re
from flask import Flask, jsonify, render_template, send_from_directory, abort
from twin.paths import RUNTIME, PUBLISHED
app=Flask(__name__)
@app.get('/')
def index(): return render_template('index.html')
@app.get('/api/medicoes')
def measurements():
    try: data=json.loads((RUNTIME/'latest.json').read_text(encoding='utf8'))
    except (OSError,ValueError): return jsonify(error='Nenhum caso publicado'),503
    return jsonify(data)
@app.get('/api/status')
def status():
    try: return jsonify(json.loads((RUNTIME/'status.json').read_text(encoding='utf8')))
    except (OSError,ValueError): return jsonify(state='idle')
@app.get('/api/images/<token>')
def image(token):
    if not re.fullmatch('[a-f0-9]{32}',token): abort(404)
    return send_from_directory(PUBLISHED,token+'.png',max_age=31536000)
@app.after_request
def cache(response):
    from flask import request
    if not request.path.startswith('/api/images/'): response.headers['Cache-Control']='no-store'
    return response
if __name__=='__main__': app.run(host='127.0.0.1',port=5000,debug=False)
