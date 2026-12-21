#!/usr/bin/env python3
"""Tidy a cut-out: drop faint leftovers and anything not joined to the main person, then crop. usage: clean_cutout.py cut.png"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
a = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).copy(); al = a[..., 3].astype(float) / 255
lab, n = ndimage.label(al > .55); big = np.argmax(ndimage.sum(np.ones_like(al), lab, range(1, n + 1))) + 1
near = ndimage.binary_dilation(lab == big, iterations=3)
a[..., 3] = (np.clip((al - .35) / .5, 0, 1) * near * 255).astype("uint8")
im = Image.fromarray(a); im.crop(im.getchannel("A").point(lambda v: 255 * (v > 40)).getbbox()).save(sys.argv[1])
