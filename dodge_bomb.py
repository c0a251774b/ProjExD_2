import math
import os
import sys
import time
from random import randint

import pygame as pg


WIDTH, HEIGHT = 1100, 650

DELTA = {
        pg.K_UP: (0, -5),
        pg.K_DOWN: (0, +5),
        pg.K_LEFT: (-5, 0),
        pg.K_RIGHT: (+5, 0),
    }

os.chdir(os.path.dirname(os.path.abspath(__file__)))

def check_bound(rct :pg.Rect) -> tuple[bool, bool]:
    """Rectが画面内にあるかの判定"""
    return (rct.right <= WIDTH and rct.left >= 0, rct.top >= 0 and rct.bottom <= HEIGHT)

def gameover(screen: pg.Surface) -> None:
    """ゲームオーバー画面の表示をする関数"""
    gameover_bg = pg.Surface((WIDTH, HEIGHT))
    pg.draw.rect(gameover_bg, (0, 0, 0), (0, 0, WIDTH, HEIGHT))

    gameover_bg.set_alpha(200)

    #文字の処理
    gameover_str = pg.font.Font(None, 80)
    txt = gameover_str.render("GAME OVER!", True, (255, 255, 255))
    txt_rect = txt.get_rect()
    txt_rect.center = WIDTH // 2, HEIGHT // 2
    gameover_bg.blit(txt, txt_rect)

    #こうかとんの表示
    sad_kk = pg.image.load("fig/8.png")
    gameover_bg.blit(sad_kk, (txt_rect.left - 50, txt_rect.top))
    gameover_bg.blit(sad_kk, (txt_rect.right + 10, txt_rect.top))

    screen.blit(gameover_bg, (0, 0))
    
    pg.display.update()
    time.sleep(5)

def calc_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """爆弾の段階を管理する関数"""
    bb_imgs = []
    
    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
    
    bb_accs = [a * 0.25 for a in range(1, 11)]

    return (bb_imgs, bb_accs)

def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """こうかとんの向きimgを返す辞書を返す関数"""
    kk_img_l = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_img_r = pg.transform.flip(kk_img_l, True, False)
        
    kk_dict = {
        (0, 0): pg.transform.rotozoom(kk_img_l, 0, 0.9),  #キー押下なし（左向き）
        (-5, 0): pg.transform.rotozoom(kk_img_l, 0, 0.9),  #左
        (-5, -5): pg.transform.rotozoom(kk_img_l, -45, 0.9),  #左上
        (0, -5): pg.transform.rotozoom(kk_img_r, 90, 0.9),  #上
        (+5, -5): pg.transform.rotozoom(kk_img_r, 45, 0.9),  #右上
        (+5, 0): pg.transform.rotozoom(kk_img_r, 0, 0.9),  #右
        (+5, +5): pg.transform.rotozoom(kk_img_r, -45, 0.9),  #右下
        (0, +5): pg.transform.rotozoom(kk_img_r, -90, 0.9),  #下
        (-5, +5): pg.transform.rotozoom(kk_img_l, 45, 0.9),  #左下
    }

    return kk_dict

#実装が間に合わなかった
# def calc_orientation(org: pg.Rect, dst: pg.Rect, current_xy: tuple[float, float]) -> tuple[float, float]:
#     def_x = dst.centerx - org.centerx
#     def_y = dst.centery - org.centery

#     norm = math.sqrt(def_x**2 + def_y**2)
    

def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    
    bg_img = pg.image.load("fig/pg_bg.jpg")

    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    bb_img = pg.Surface((20, 20))
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)
    bb_img.set_colorkey((0, 0, 0))

    bb_rct = bb_img.get_rect()
    bb_rct.center = randint(0, 1090), randint(0, 640), 
    
    clock = pg.time.Clock()
    tmr = 0

    vx = 5 
    vy = 5

    img_lst, accs_lst = calc_bb_imgs()
    kk_dict = get_kk_imgs()
    
    while True:
        avx = vx*accs_lst[min(tmr//200, 9)]
        bb_img = img_lst[min(tmr//200, 9)]
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height

        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        
        screen.blit(bg_img, [0, 0])
        screen.blit(bb_img, bb_rct)

        key_lst = pg.key.get_pressed()
        sum_mv = (0, 0)
        
        for key, value in DELTA.items():
            if key_lst[key]:
                sum_mv = value

        kk_rct.move_ip(sum_mv)
        screen.blit(kk_dict[sum_mv], kk_rct)
        
        kk_in = all(check_bound(kk_rct))
        if not kk_in:
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])

        bb_rct.move_ip(avx, vy)

        bb_in =check_bound(bb_rct)
        if not bb_in[0]:
            vx *= -1

        if not bb_in[1]:
            vy *= -1

        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return None
        
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
