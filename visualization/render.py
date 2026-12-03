import sys
from paraview.simple import (LoadState, FindViewOrCreate, SetActiveView, GetLayout, Render, SaveScreenshot, _DisableFirstRenderCameraReset)
state, vtu, png = sys.argv[1:]
_DisableFirstRenderCameraReset()
LoadState(state, filenames=[{'name':'case_10_t0001.vtu','FileName':vtu}])
view=FindViewOrCreate('RenderView1',viewtype='RenderView')
SetActiveView(view)
layout=GetLayout(); layout.SetSize(1080,1080)
view.Set(InteractionMode='2D',CameraPosition=[0,0.010706779488504431,6.556980562426879],CameraFocalPoint=[0,0.010706779488504431,-1e-20],CameraParallelScale=0.5407392631646405)
Render(view)
SaveScreenshot(png,viewOrLayout=layout,ImageResolution=[1080,1080],CompressionLevel=0)
