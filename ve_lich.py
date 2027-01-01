import argparse
import datetime
import calendar
from PIL import ImageDraw, ImageFont
from event_layer import render_background, choose_ink

def tao_hinh_nen_lich(hom_nay=None, duong_dan_day_du="tri_wallpaper.png"):
    # 1–2. Daily original art selected by Vietnam's local date.
    hom_nay = hom_nay or datetime.datetime.now(
        datetime.timezone(datetime.timedelta(hours=7))).date()
    W, H = 1170, 2532
    img, theme, is_event = render_background(hom_nay, (W, H))
    background = img.copy()
    draw = ImageDraw.Draw(img)

    # 3. Nạp Font
    try:
        font_thang = ImageFont.truetype("font.ttf", 32)
        font_dem_nguoc = ImageFont.truetype("font.ttf", 45)
        font_event = ImageFont.truetype("font.ttf", 29)
    except:
        font_thang = font_dem_nguoc = font_event = ImageFont.load_default()

    # 4. Thông số lưới Lịch
    kc_hat = 38; r = 8
    w_thang = 6 * kc_hat
    kc_thang_x = 340; kc_thang_y = 350
    w_tong_grid = (2 * kc_thang_x) + w_thang
    margin_x = (W - w_tong_grid) // 2
    margin_y = 850

    # 5. XỬ LÝ NGÀY THÁNG (Tự động cập nhật theo giờ Việt Nam UTC+7)
    nam_hien_tai = hom_nay.year

    # Mốc Tử vi (ngày dương lịch, UTC+7; gồm cả ngày đầu và cuối)
    vung_do = [(datetime.date(2026, 4, 17), datetime.date(2026, 5, 16)), (datetime.date(2026, 11, 9), datetime.date(2026, 12, 8)),
               (datetime.date(2027, 6, 5), datetime.date(2027, 7, 3)), (datetime.date(2027, 9, 1), datetime.date(2027, 9, 29))]
    vung_xanh = [(datetime.date(2026, 3, 19), datetime.date(2026, 4, 16)), (datetime.date(2026, 7, 14), datetime.date(2026, 8, 12)),
                 (datetime.date(2027, 3, 8), datetime.date(2027, 4, 6)), (datetime.date(2027, 7, 4), datetime.date(2027, 8, 1))]
    vung_cam = [(datetime.date(2026, 2, 17), datetime.date(2026, 3, 18)),
                (datetime.date(2027, 4, 7), datetime.date(2027, 5, 5)),
                (datetime.date(2027, 5, 6), datetime.date(2027, 6, 4)),
                (datetime.date(2027, 10, 29), datetime.date(2027, 11, 27))]

    # 6. Bảng màu
    COLOR_PAST = (255, 255, 255, 255)       
    COLOR_TODAY = (255, 87, 34, 255)        
    COLOR_FUTURE_NORMAL = (84, 84, 88, 255) 
    COLOR_DIM_RED = (188, 74, 86, 255)    
    COLOR_DIM_GREEN = (88, 159, 110, 255)  
    COLOR_DIM_ORANGE = (191, 151, 65, 255) 

    def lay_mau_tuong_lai(ngay_dang_xet):
        for start, end in vung_do:
            if start <= ngay_dang_xet <= end: return COLOR_DIM_RED
        for start, end in vung_xanh:
            if start <= ngay_dang_xet <= end: return COLOR_DIM_GREEN
        for start, end in vung_cam:
            if start <= ngay_dang_xet <= end: return COLOR_DIM_ORANGE
        return COLOR_FUTURE_NORMAL

    # 7. Vẽ Lưới 365 ngày
    for thang in range(1, 13):
        col_thang = (thang - 1) % 3; row_thang = (thang - 1) // 3
        toa_do_x_thang = margin_x + col_thang * kc_thang_x
        toa_do_y_thang = margin_y + row_thang * kc_thang_y

        ten_thang = calendar.month_abbr[thang]
        bbox_text = draw.textbbox((0, 0), ten_thang, font=font_thang)
        x_text = toa_do_x_thang + w_thang - (bbox_text[2] - bbox_text[0]) + r
        y_text = toa_do_y_thang - 60
        box = tuple(v + (x_text if i%2==0 else y_text) for i,v in enumerate(bbox_text))
        ink = choose_ink(background,box,(180,183,190),[(245,245,245),(0,0,0)])
        draw.text((x_text, y_text), ten_thang, font=font_thang, fill=ink)

# Lấy thêm thông tin mùng 1 là Thứ mấy (first_weekday)
        first_weekday, so_ngay_trong_thang = calendar.monthrange(nam_hien_tai, thang)
        
        for ngay in range(1, so_ngay_trong_thang + 1):
            ngay_xet = datetime.date(nam_hien_tai, thang, ngay)
            
            # Tính toán lại tọa độ lưới
            vi_tri_tren_luoi = first_weekday + (ngay - 1)
            row_hat = vi_tri_tren_luoi // 7
            col_hat = vi_tri_tren_luoi % 7
            x = toa_do_x_thang + col_hat * kc_hat
            y = toa_do_y_thang + row_hat * kc_hat
            bbox = [x - r, y - r, x + r, y + r]

            if ngay_xet < hom_nay:
                draw.ellipse(bbox, fill=COLOR_PAST) 
            elif ngay_xet == hom_nay:
                draw.ellipse([x-r-2, y-r-2, x+r+2, y+r+2], fill=choose_ink(background,(x-r-2,y-r-2,x+r+2,y+r+2),COLOR_TODAY[:3],[(255,175,110),(255,242,215)],3)) 
            else:
                draw.ellipse(bbox, fill=lay_mau_tuong_lai(ngay_xet)) 

    # 8. Vẽ Đếm ngược
    cuoi_nam = datetime.date(nam_hien_tai, 12, 31)
    text_dem_nguoc = f"{(cuoi_nam - hom_nay).days}d left"
    bbox_text = draw.textbbox((0, 0), text_dem_nguoc, font=font_dem_nguoc)
    x_text = (W - (bbox_text[2] - bbox_text[0])) // 2
    box = tuple(v + (x_text if i%2==0 else 2150) for i,v in enumerate(bbox_text))
    draw.text((x_text, 2150), text_dem_nguoc, font=font_dem_nguoc,
              fill=choose_ink(background,box,COLOR_TODAY[:3],[(255,175,110),(255,242,215),(255,255,255)]))
    if is_event:
        bbox = font_event.getbbox(theme.title)
        x = (W - (bbox[2] - bbox[0])) // 2
        y = 2225
        box = tuple(v + (x if i%2==0 else y) for i,v in enumerate(bbox))
        draw.text((x,y), theme.title, font=font_event,
                  fill=choose_ink(background,box,theme.colors[-1],[(245,245,245),(0,0,0)]))

    # 9. Xuất file
    img.save(duong_dan_day_du, format="PNG", quality=100)
    print(f"✅ Đã lưu ảnh thành công: {duong_dan_day_du}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="TRI Calendar — Seasonal & Event Layer")
    parser.add_argument("--date", type=datetime.date.fromisoformat,
                        help="Preview a date YYYY-MM-DD (Vietnam date)")
    parser.add_argument("--output", default="tri_wallpaper.png")
    args = parser.parse_args()
    tao_hinh_nen_lich(args.date, args.output)
