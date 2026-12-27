"""RAZ Anime Studio — original Selene portrait, artistic benchmark.
Uses existing Vector Studio V2 API; does not modify any shared modules.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'vector_studio_v2'))
from core.scene import Scene
from core.style import Style
from anime_shading import linear_material
from exporters.svg import export_svg
from exporters.raster import render_svg_to_png

OUT = Path('/sdcard/Download/RAZ_Anime_Studio/Study_006')
OUT.mkdir(parents=True, exist_ok=True)
s = Scene(width=720, height=900, background=None, title='Selene — Original Portrait 006')
INK='#403044'; HAIR='#c9c3dd'; PALE='#e9e4f2'; SHADE='#a198bc'; DEEP='#625575'
SKIN='#f8daca'; SKSH='#dba8ad'; SKINK='#805767'; GOLD='#d2a66b'; DARK='#392b48'

def commands(d):
    """Convert our explicit absolute path notation into native V2 commands."""
    t=d.split(); i=0; result=[]
    arity={'M':2,'L':2,'Q':4,'C':6,'Z':0}
    while i<len(t):
        op=t[i]; n=arity[op]; i+=1
        result.append((op,*map(float,t[i:i+n]))); i+=n
    return result

def path(g,d,fill=None,stroke=None,sw=1.5,opacity=1):
    return g.add_path(commands(d),Style(fill=fill,stroke=stroke,stroke_width=sw,fill_opacity=opacity))

def line(g,d,color=INK,sw=1.5):
    return path(g,d,stroke=color,sw=sw)

def ellipse(g,x,y,rx,ry,fill,stroke=None,sw=1.0):
    return g.add_ellipse(x,y,rx,ry,Style(fill=fill,stroke=stroke,stroke_width=sw))

def grad(name,stops,direction=(0,0,1,1)):
    return linear_material(s,name,stops,direction=direction)

def clip(g,name,d):
    s.add_clip_path(name,commands(d)); return g.add_group(name,clip_id=name)

silver=grad('silver',[(0,'#f2eef8'),(.46,'#d7d0e7'),(1,'#afa4c9')],(0,0,.8,1))
back=grad('back_silver',[(0,'#aca1c4'),(.5,'#756583'),(1,'#988bad')])
cloth=grad('violet',[(0,'#59436b'),(.5,'#382a4a'),(1,'#241d37')])
metal=grad('metal',[(0,'#fff0be'),(.3,'#d5a76c'),(.55,'#98643e'),(.8,'#f1cd88'),(1,'#bd8c53')])
iris=grad('iris',[(0,'#16434d'),(.42,'#27766e'),(.76,'#60c7a6'),(1,'#c7f0c5')],(0,0,0,1))
# REAR MASS: uneven, overlapping tapered silhouettes, rather than a hem.
g=s.add_layer('01_rear_hair')
path(g,'M 347 78 C 207 64 131 150 128 292 C 126 416 111 495 76 600 C 61 652 72 714 36 754 Q 112 733 138 683 C 119 747 138 789 113 840 Q 176 806 208 760 Q 214 821 188 862 C 267 834 291 783 330 797 Q 366 854 407 866 Q 400 821 429 789 C 470 817 501 851 555 855 Q 525 799 548 757 Q 598 818 649 812 C 612 766 646 690 641 642 C 637 530 582 424 589 308 C 598 159 500 70 347 78 Z',back,INK,2.8)
path(g,'M 157 249 C 144 409 167 482 99 638 Q 82 692 55 736 C 136 680 171 593 184 505 C 198 413 160 349 157 249 Z','#8b7b9f')
path(g,'M 186 406 C 211 556 145 706 141 798 C 204 754 234 623 217 555 Q 201 473 186 406 Z','#a49abd')
path(g,'M 524 251 C 552 409 519 486 578 628 C 601 683 581 753 627 791 C 611 708 650 681 602 559 Q 548 422 524 251 Z','#a99fc2')
path(g,'M 511 449 C 510 586 478 690 534 818 Q 493 779 471 728 C 448 654 503 554 511 449 Z','#594a6e')
line(g,'M 148 402 C 160 510 115 617 111 680','#b6abc9',1.3)
line(g,'M 559 393 C 554 493 612 585 610 666','#c2b4d0',1.2)
# NECK AND SHOULDERS
g=s.add_layer('02_neck_shoulders')
path(g,'M 294 456 C 301 500 293 545 268 563 C 234 580 176 587 142 624 Q 108 661 92 747 L 628 747 Q 612 661 577 624 C 540 587 485 579 451 563 C 425 544 419 497 425 452 Z',SKIN,INK,2.3)
path(g,'M 296 468 Q 361 529 424 468 C 422 511 424 538 445 558 Q 376 543 332 525 L 294 542 Q 301 509 296 468 Z',SKSH)
line(g,'M 237 595 Q 289 586 326 611 M 393 611 Q 436 587 481 595',SKINK,1.25)
# FACE
g=s.add_layer('03_face')
face='M 357 135 C 258 125 208 187 201 277 C 196 337 218 403 246 445 C 277 484 323 513 351 521 Q 359 524 367 521 C 405 508 452 475 480 435 C 508 393 520 337 515 274 C 508 183 454 130 357 135 Z'
for x in (201,515):
    ellipse(g,x,350,21,38,SKIN,SKINK,1.7)
    k=1 if x==201 else -1
    line(g,f'M {x} 330 Q {x-12*k} 344 {x+2*k} 364',SKINK,1.1)
path(g,face,SKIN,INK,2.2)
f=clip(g,'face_clip',face)
path(f,'M 455 154 C 510 217 503 279 501 330 C 497 399 448 478 366 522 L 538 529 L 552 143 Z', '#e9b8b8')
path(f,'M 207 271 Q 246 242 276 247 Q 239 257 210 300 Z','#e3aeb2')
# Subtle cheek blush accents, not hard circular blobs.
# Blush is represented by sparse fine marks; avoid an artificial solid patch.

for x,y in [(249,383),(258,381),(267,380),(450,381),(459,380),(468,379)]:
    line(f,f'M {x} {y} Q {x-2} {y+3} {x-4} {y+6}', '#d797a2',.85)
# EYES: authored lash silhouette, broad iris with layered shapes.
g=s.add_layer('04_eyes_expression')
def eye(side):
    if side=='left':
        shape='M 225 324 C 247 301 282 299 310 313 Q 328 320 339 332 C 313 352 270 357 238 338 Z'
        upper='M 218 313 Q 229 319 235 316 C 264 292 309 298 339 332 Q 312 309 286 308 Q 250 303 232 330 Z'
        lower='M 238 338 Q 270 358 315 345 Q 287 359 258 350 Z'
        x=282; y=329
        crease='M 239 299 Q 280 283 318 305'
        lashes=['M 236 319 Q 224 311 221 302 Q 231 311 245 313 Z','M 246 312 Q 234 303 233 297 Q 243 304 254 307 Z']
    else:
        shape='M 381 332 Q 392 320 410 313 C 440 299 472 301 494 324 L 481 338 C 449 357 407 352 381 332 Z'
        upper='M 381 332 C 411 298 456 292 485 316 Q 492 319 503 310 L 488 330 Q 470 303 434 308 Q 407 309 381 332 Z'
        lower='M 405 345 Q 450 358 481 338 Q 461 351 432 353 Z'
        x=438; y=329
        crease='M 402 305 Q 440 283 480 299'
        lashes=['M 474 313 Q 489 309 495 300 Q 493 310 485 319 Z','M 465 307 Q 477 303 483 295 Q 481 305 474 312 Z']
    path(g,shape,'#fff8f2','#6e4b61',1.1)
    q=clip(g,side+'_eye_clip',shape)
    ellipse(q,x,y,23,31,iris,'#27545b',1.25)
    ellipse(q,x,y-3,9,21,'#203e4b')
    path(q,f'M {x-19} {y+8} Q {x-15} {y+24} {x} {y+25} Q {x+14} {y+22} {x+19} {y+8} Q {x+8} {y+18} {x} {y+17} Q {x-10} {y+18} {x-19} {y+8} Z','#97d9b3')
    for dx,dy in [(-14,10),(-9,16),(8,15),(14,8)]:
        line(q,f'M {x+dx} {y+dy} Q {x+dx*.8} {y+dy-4} {x+dx*.55} {y+dy-6}','#d5f0c8',.8)
    path(q,shape,'#66506d',opacity=.08)
    ellipse(q,x-9,y-10,6.5,8.5,'#fffdfa')
    ellipse(q,x+12,y+10,3,3.8,'#ecffdf')
    path(g,upper,INK)
    path(g,lower,'#795365')
    for d in lashes: path(g,d,INK)
    line(g,crease,'#ac8190',1.25)
eye('left'); eye('right')
# Brow shape, soft restrained nose and mouth.
path(g,'M 236 280 Q 274 257 320 277 Q 286 266 243 284 Z','#766078')
path(g,'M 400 277 Q 445 257 482 280 L 477 284 Q 435 266 400 277 Z','#766078')
path(g,'M 359 358 Q 356 383 348 390 Q 357 398 367 391 Q 358 389 359 358 Z','#e2b1ad')
line(g,'M 348 391 Q 352 395 358 392',SKINK,1.25)
path(g,'M 333 435 Q 347 430 358 434 Q 367 430 385 435 Q 360 445 333 435 Z','#c0808c')
line(g,'M 333 435 Q 349 438 358 436 Q 371 438 385 435','#9a6273',1.1)
path(g,'M 342 441 Q 360 446 376 441 Q 361 450 342 441 Z','#ebafb3')
# OUTFIT: collar and shoulders provide context for hair overlap.
g=s.add_layer('05_costume')
path(g,'M 270 555 Q 308 583 359 600 Q 412 581 450 555 L 478 583 C 548 590 592 619 621 676 L 658 830 Q 541 868 359 878 Q 178 868 62 830 L 99 675 C 131 619 169 594 242 583 Z',cloth,INK,2.8)
path(g,'M 270 555 L 248 582 Q 283 630 359 666 Q 433 630 470 582 L 450 555 Q 413 589 359 609 Q 306 589 270 555 Z','#231e34',INK,1.8)
line(g,'M 270 562 Q 309 601 359 619 Q 410 601 450 562',GOLD,3)
line(g,'M 254 586 Q 292 634 359 660 Q 429 634 464 586',GOLD,2)
path(g,'M 100 675 Q 159 634 231 670 C 251 713 244 766 205 854 Q 135 844 62 830 Z','#493759')
path(g,'M 621 675 Q 558 633 488 670 C 468 713 476 766 515 854 Q 586 844 658 830 Z','#473453')
line(g,'M 108 684 Q 167 655 222 686 M 612 684 Q 552 655 497 686',GOLD,2.2)
path(g,'M 253 700 Q 306 735 359 755 Q 414 735 465 700 L 442 873 Q 360 885 277 873 Z','#291f3c',INK,2)
line(g,'M 265 718 Q 311 755 359 770 Q 410 755 453 718',GOLD,2)
path(g,'M 359 637 L 381 663 L 359 692 L 337 663 Z',metal,'#91633d',1.3)
path(g,'M 359 645 L 373 663 L 359 682 L 345 663 Z','#487e7e','#28515b',1.5)
path(g,'M 359 648 L 346 663 L 359 661 Z','#a0dfc7')
# FRONT HAIR: continuous scalp mass with designed fringe points; no rectangular roots.
g=s.add_layer('06_front_hair')
# Front locks: each is its own pointed silhouette, overlaps hide the root.
# Left outer flowing clump.
path(g,'M 180 207 C 155 267 172 335 161 414 C 148 506 83 590 101 689 C 110 735 84 780 54 810 C 125 787 161 740 158 683 C 152 615 198 532 207 456 C 217 386 189 319 207 263 Q 218 231 231 208 C 210 192 194 194 180 207 Z',silver)
path(g,'M 180 213 C 156 291 187 357 166 443 C 147 521 103 609 113 669 C 126 726 95 778 54 810 C 139 774 151 726 145 668 C 134 591 192 513 192 422 C 192 327 177 276 180 213 Z','#a398bd')
line(g,'M 180 207 C 155 267 172 335 161 414 C 148 506 83 590 101 689 C 110 735 84 780 54 810 Q 167 768 158 683 C 152 615 198 532 207 456',INK,2.2)
line(g,'M 194 248 C 173 338 203 377 180 467','#9384aa',1.35)
line(g,'M 128 592 C 104 650 142 703 116 748','#84769a',1.2)
# Narrow inner lock, revealing collar and cheek behind it.
path(g,'M 212 239 C 176 331 231 390 215 472 C 200 541 190 584 220 643 Q 229 670 209 708 C 257 672 257 630 239 590 C 215 543 251 483 243 430 C 232 364 207 314 228 266 Q 234 251 247 241 Z',PALE)
path(g,'M 217 267 C 197 332 239 401 228 472 Q 212 536 227 584 C 251 642 242 681 209 708 Q 266 675 245 613 C 219 557 251 487 243 430 Q 220 345 217 267 Z','#b6a9cd')
line(g,'M 212 278 C 190 350 233 405 215 472 C 200 541 190 584 220 643 Q 229 670 209 708 C 257 672 257 630 239 590',INK,1.75)
# Right side: different rhythm, long sweep crossing shoulder.
path(g,'M 487 203 C 542 244 524 330 544 415 C 570 523 635 556 619 649 C 610 700 632 752 676 768 C 597 766 559 708 572 644 C 589 566 532 531 510 467 C 482 385 513 313 475 252 Q 465 224 455 205 Z',silver)
path(g,'M 501 231 C 541 296 503 355 537 454 C 566 537 611 571 601 644 Q 588 729 676 768 C 602 765 560 706 574 641 C 587 568 532 531 510 467 C 482 385 513 313 475 252 Z','#aa9dc2')
line(g,'M 487 203 C 542 244 524 330 544 415 C 570 523 635 556 619 649 C 610 700 632 752 676 768 C 597 766 559 708 572 644 C 589 566 532 531 510 467',INK,2.2)
line(g,'M 517 287 C 530 348 514 394 549 466','#8e80a5',1.3)
line(g,'M 588 560 C 616 604 589 657 602 695','#8e80a5',1.2)
# Smaller face-framing right clump, separated from the larger sweep.
path(g,'M 478 247 C 500 291 478 352 491 415 C 505 481 467 538 482 584 Q 489 608 466 649 C 511 619 524 582 510 548 C 497 507 537 467 521 412 C 506 345 523 293 498 251 Z',PALE)
path(g,'M 488 268 C 509 340 492 372 507 421 C 522 471 488 508 496 553 Q 514 607 466 649 Q 528 612 510 548 C 497 507 537 467 521 412 Q 504 340 505 300 Z','#b9acd0')
line(g,'M 481 258 C 500 291 478 352 491 415 C 505 481 467 538 482 584 Q 489 608 466 649 C 511 619 524 582 510 548',INK,1.75)
# Crown is drawn after side locks to occlude their roots.
fringe='M 340 82 C 225 64 140 139 141 280 C 141 333 161 373 184 408 C 174 358 190 300 219 265 C 242 239 274 226 304 188 Q 290 237 252 267 C 314 248 353 211 375 154 Q 389 218 363 268 Q 420 235 437 181 C 464 198 473 239 482 277 Q 509 309 518 377 C 550 337 573 270 567 222 C 561 143 501 80 415 80 Q 375 70 340 82 Z'
path(g,fringe,silver,INK,2.5)
c=clip(g,'fringe_clip',fringe)
# Flowing, unequal tonal masses (not per-lock gloss stripes).
path(c,'M 383 82 C 269 107 252 164 208 242 Q 174 291 177 348 C 194 283 243 266 282 214 C 315 169 337 112 383 82 Z','#b0a4ca')
path(c,'M 377 91 C 335 152 307 228 252 267 Q 331 240 363 190 Q 377 163 377 91 Z','#a69abb')
path(c,'M 403 85 Q 427 133 415 178 C 411 216 390 247 363 268 Q 421 233 442 185 C 444 146 428 111 403 85 Z','#a99dbf')
path(c,'M 450 90 C 529 132 517 219 538 261 Q 554 288 518 377 Q 576 320 577 231 C 574 156 527 99 450 90 Z','#a99fc4')
# Restrained broken sheen, follows crown and bends around the part.
path(c,'M 203 157 C 230 128 262 109 300 103 Q 275 116 256 133 L 237 142 L 225 158 Q 218 153 203 157 Z','#f4eff9')
path(c,'M 274 124 Q 312 99 351 93 Q 325 104 306 119 L 293 120 L 282 132 Z','#eee8f5')
path(c,'M 421 101 Q 457 110 478 130 L 467 127 L 454 131 Q 440 116 421 101 Z','#eee7f4')
line(c,'M 343 91 C 278 113 258 183 217 237','#887a9f',1.15)
line(c,'M 359 97 C 335 137 328 178 306 208','#8e81a5',1.1)
line(c,'M 401 92 Q 427 142 419 180','#8d7fa4',1.2)
line(c,'M 471 122 Q 507 160 511 213','#a194b7',1.1)
# Thin flyaways: open curves, deliberate asymmetric placement.
line(g,'M 155 198 C 117 251 138 323 119 358','#86789b',1.1)
line(g,'M 557 210 C 604 259 570 323 601 382','#86789b',1.1)
line(g,'M 97 636 C 55 694 76 735 42 764','#9c8db2',1.2)
# Jewellery placed on top of hair; simple original filigree.
g=s.add_layer('07_ornaments')
path(g,'M 383 111 Q 405 128 427 123 Q 445 120 456 107 Q 447 137 424 141 Q 401 143 383 111 Z',metal,'#946a47',1.15)
path(g,'M 407 123 L 424 106 L 441 123 L 424 145 Z',metal,'#946a47',1.3)
path(g,'M 424 111 L 436 123 L 424 139 L 412 123 Z','#3c897e','#32645e',1)
path(g,'M 424 112 L 413 123 L 424 121 Z','#b1e5cf')
for x,y in [(395,126),(452,119)]: ellipse(g,x,y,2.7,2.7,'#fff0bb','#95663c',.7)
# Export vector master and raster review.
s.save_json(OUT/'Selene_006.scene.json')
svg=export_svg(s,OUT/'Selene_006.svg',include_background=False)
render_svg_to_png(svg,OUT/'Selene_006.png',width=1440,height=1800,background=None)
print('Study 006 — original hand-authored portrait')
print('Layers:',len(s.layers),'Paths:',s.path_count(),'Clips:',len(s.clips),'Gradients:',len(s.gradients))
print('Output:',OUT)
