import sys
from kit import *

OUT = '/home/user/Rayan-Bou-debs/social-posts/'
import os; os.makedirs(OUT, exist_ok=True)


def post1():
    """Christmas sale – up to 50% off."""
    img = gradient((249, 238, 231), (236, 214, 203))
    img = light_stripes(img, 22)
    img = radial_glow(img, 540, 980, 520, (255, 246, 236), 0.6)
    # garland across the top corners
    pine_branch(img, [(-40, 120), (90, 70), (210, 40), (300, -20)], thick=46, seed=4,
                ornaments=[(118, 128, 22, 'red'), (225, 92, 18, 'gold')])
    pine_branch(img, [(1120, 120), (990, 70), (870, 40), (780, -20)], thick=46, seed=8,
                ornaments=[(962, 128, 22, 'gold'), (855, 92, 18, 'red')])
    paste_logo(img, 540, 52, 300, GOLD)
    text(img, (540, 310), 'Joyeux Noël', font('script', 92), BURG)
    rule(img, 540, 432, 190, GOLD, gap=20)
    text(img, (540, 455), 'CHRISTMAS SALE', font('sans', 22, 500), GOLD, track=9)
    text(img, (540, 500), 'up to', font('serif-i', 46, 500), GOLD)
    text(img, (540, 528), '50% OFF', font('serif', 168, 600), BURG, features=['lnum'])
    text(img, (540, 712), 'BEAUTY  ·  SELF-CARE  ·  WELLNESS', font('sans', 17, 500), GOLD, track=4)
    for x, y, s in [(110, 400, 22), (975, 380, 26), (165, 640, 14), (930, 620, 16), (80, 560, 12), (1010, 520, 12)]:
        snowflake(img, x, y, s, GOLD + (200,), 1.6)
    for x, y, s in [(240, 300, 8), (850, 280, 9), (300, 470, 6), (800, 460, 6)]:
        sparkle(img, x, y, s)
    # products on a podium
    podium(img, 540, 1080, 760, 80)
    pump(img, 330, 1092, 0.78)
    serum(img, 455, 1110, 0.95)
    perfume(img, 628, 1110, 0.95)
    jar(img, 790, 1100, 0.78)
    bauble(img, 240, 1110, 26, 'red')
    bauble(img, 875, 1128, 20, 'gold')
    pine_branch(img, [(170, 1135), (260, 1150), (350, 1160)], thick=26, seed=11, density=0.8)
    pine_branch(img, [(910, 1135), (830, 1152), (760, 1162)], thick=26, seed=12, density=0.8)
    pill(img, 540, 1232, 420, 64, BURG, 'SHOP NOW', font('sans', 22, 600), CREAM, track=8)
    text(img, (540, 1282), 'yunelle-lb.myshopify.com   ·   Delivery all over Lebanon',
         font('sans', 17, 500), GOLD, track=1.5)
    return finish(img, OUT + '1-christmas-sale-50-off.jpg')


def post2():
    """Gift the glow – dark burgundy gift post."""
    img = gradient((104, 22, 34), (58, 10, 20))
    img = radial_glow(img, 540, 900, 560, (170, 70, 60), 0.35)
    img = bokeh(img, 70, (255, 214, 160), (0, 0, 1080, 1350), rmin=4, rmax=22, amax=70, seed=5)
    paste_logo(img, 540, 60, 300, GOLD_L)
    text(img, (540, 315), 'Le cadeau parfait', font('script', 84), GOLD_L)
    text(img, (540, 430), 'GIFT THE GLOW', font('serif', 92, 500), CREAM, track=6)
    rule(img, 540, 560, 210, GOLD_L, gap=22)
    text(img, (540, 585), 'Beauty & self-care gifts for everyone you love', font('serif-i', 34, 500), (240, 220, 205))
    for x, y, s in [(110, 150, 24), (980, 170, 28), (70, 470, 14), (1010, 480, 16), (190, 640, 12), (900, 660, 12)]:
        snowflake(img, x, y, s, GOLD_L + (210,), 1.6)
    # gift scene
    shadow(img, 540, 1160, 940, 60, strength=140, blur=30)
    gift_box(img, 300, 1160, 270, 240, color=(238, 226, 214), ribbon=GOLD)
    gift_box(img, 815, 1160, 220, 190, color=(150, 26, 40), ribbon=GOLD_L)
    pump(img, 620, 1165, 1.0, color=(246, 236, 228))
    serum(img, 470, 1170, 1.15)
    jar(img, 735, 1178, 0.7, color=(242, 220, 212))
    lipstick(img, 175, 1185, 0.85)
    bauble(img, 940, 1170, 26, 'gold')
    bauble(img, 95, 1168, 20, 'cream')
    pine_branch(img, [(60, 1205), (300, 1198), (540, 1208), (780, 1200), (1020, 1210)], thick=34, seed=21,
                density=0.9, ornaments=[(420, 1214, 16, 'gold'), (660, 1210, 16, 'red'), (880, 1214, 14, 'gold')])
    pill(img, 540, 1268, 460, 62, GOLD_L, 'ORDER YOUR GIFTS', font('sans', 21, 600), (90, 16, 28), track=7)
    text(img, (540, 1312), 'yunelle-lb.myshopify.com', font('sans', 17, 500), GOLD_L, track=3)
    return finish(img, OUT + '2-gift-the-glow.jpg')


def post3():
    """Holiday glow routine + brand promises."""
    img = gradient((250, 242, 236), (240, 224, 214))
    img = light_stripes(img, 18)
    img = radial_glow(img, 540, 760, 520, (255, 250, 244), 0.6)
    paste_logo(img, 540, 48, 250, GOLD)
    text(img, (540, 262), 'Révélez votre éclat', font('script', 74), GOLD)
    text(img, (540, 360), 'YOUR HOLIDAY', font('serif', 70, 500), BURG, track=5)
    text(img, (540, 432), 'GLOW ROUTINE', font('serif', 70, 500), BURG, track=5)
    rule(img, 540, 540, 170, GOLD, gap=18)
    # three steps
    xs = [250, 540, 830]
    podium(img, 540, 900, 900, 60, color=(240, 230, 222))
    tube(img, xs[0], 905, 0.95)
    serum(img, xs[1], 905, 1.08, glass=(196, 138, 128))
    jar(img, xs[2], 905, 0.9)
    pine_branch(img, [(30, 940), (120, 960)], thick=24, seed=31, density=0.8)
    pine_branch(img, [(1050, 940), (960, 960)], thick=24, seed=32, density=0.8)
    for x, n, t, sub in [(xs[0], '01', 'CLEANSE', 'Fresh & clear'), (xs[1], '02', 'TREAT', 'Nourish & repair'),
                         (xs[2], '03', 'GLOW', 'Hydrate & shine')]:
        text(img, (x, 990), n, font('serif-i', 36, 500), GOLD, features=['lnum'])
        text(img, (x, 1032), t, font('sans', 22, 600), BURG, track=6)
        text(img, (x, 1066), sub, font('serif-i', 26, 500), GOLD)
    # promise bar
    d = ImageDraw.Draw(img)
    d.line((u(90), u(1130), u(990), u(1130)), fill=GOLD + (120,), width=u(1))
    for x, ic, t in [(225, icon_truck, 'DELIVERY ALL\nOVER LEBANON'), (540, icon_star, 'PREMIUM\nQUALITY'),
                     (855, icon_heart, 'CURATED\nWITH LOVE')]:
        ic(img, x, 1165, 20, GOLD)
        for i, line in enumerate(t.split('\n')):
            text(img, (x, 1198 + i * 22), line, font('sans', 15, 600), GOLD, track=3)
    pill(img, 540, 1290, 520, 56, BURG, 'SHOP  ·  yunelle-lb.myshopify.com', font('sans', 18, 600), CREAM, track=2)
    for x, y, s in [(120, 300, 18), (960, 290, 20), (90, 600, 12), (995, 620, 12)]:
        snowflake(img, x, y, s, GOLD + (170,), 1.5)
    return finish(img, OUT + '3-holiday-glow-routine.jpg')


which = sys.argv[1:] or ['1', '2', '3']
for w in which:
    {'1': post1, '2': post2, '3': post3}[w]()
print('done')
