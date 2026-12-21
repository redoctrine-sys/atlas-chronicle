"""Instantiate static Alegreya Bold/Regular/Italic from the variable fonts (resvg does not pick VF weights). Usage: python -I make_fonts.py <data_dir> <out_dir>"""
import sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
D,O=sys.argv[1].rstrip('/\')+'/',sys.argv[2].rstrip('/\')+'/'
for src,loc,name in (('Alegreya-VF.ttf',{'wght':700},'Alegreya-Bold.ttf'),('Alegreya-VF.ttf',{'wght':400},'Alegreya-Regular.ttf'),('Alegreya-Italic-VF.ttf',{'wght':400},'Alegreya-Italic.ttf')):
    instancer.instantiateVariableFont(TTFont(D+src),loc,updateFontNames=True).save(O+name)
