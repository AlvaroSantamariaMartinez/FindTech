import sys,os,logging
sys.path.insert(0,'/home/user/mranalyzer'); logging.basicConfig(level=20)
from pathlib import Path
import SimpleITK as sitk, numpy as np
from mranalyzer import synthseg, parcelacion as P
for m,h in ((synthseg,'SynthSeg/synthseg_1.0.h5'),(P,'SynthSegParc/synthseg_parc_2.0.h5')):
    synthseg._convertir(Path(os.environ['MRANALYZER_DATOS'])/'herramientas'/h)
im=sitk.ReadImage('datos/sub-01_ses-test_T1w.nii.gz')
e=synthseg.segmentar(im); p=P.parcelar(im,e)
sitk.WriteImage(e,'seg.nii.gz'); sitk.WriteImage(p,'parc.nii.gz')
a=sitk.GetArrayFromImage(e); r,s=P.repartir(p,a,e)
np.savez_compressed('etiquetas.npz',seg=a,reg=r); print(a.shape,e.GetSpacing(),s,len(np.unique(r))-1)
for l in np.unique(a): print(l,(a==l).sum()/1000)
