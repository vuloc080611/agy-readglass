# Clearframe (`agy-readglass`)

> Theme kính cho Antigravity theo ca làm việc — chữ vẫn đọc rõ cả buổi.
>
> **Ngôn ngữ:** [🇺🇸 English](./README.md) | **🇻🇳 Tiếng Việt**

[![Validate Clearframe](https://github.com/vuloc080611/agy-readglass/actions/workflows/validate.yml/badge.svg)](https://github.com/vuloc080611/agy-readglass/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-e0a45a.svg)](./LICENSE)
[![Python Stdlib Only](https://img.shields.io/badge/Python-3.10%2B%20Stdlib-3ecf8e)](./src/clearframe_core)

---

## Vấn đề & Cách Clearframe giải quyết

Nhiều theme kính cho Antigravity trông bắt mắt khi vừa mở nhưng chỉ sau 20 phút code hoặc review diff, chữ trên sidebar, timestamp và thẻ AI bị chìm vào nền hoặc phát sáng gây mỏi mắt (halation — đặc biệt với chữ tiếng Việt có dấu `ệ, ợ, ẫ, ữ`).

**Clearframe** là bộ **preset pack + bộ công cụ kiểm toán/cứu độ đọc + hỗ trợ ảnh nền + 3 Agent Skills** theo kiến trúc **Zero-Daemon Hybrid** (không đụng `app.asar`, không daemon chạy ngầm):

- **7 preset theo ca làm việc (`Deep Ink` mặc định):** gồm 6 preset tối ưu cho công việc tập trung/đọc diff/ánh sáng ban ngày và preset thứ 7 **Violet Dusk** đi kèm hình nền SVG abstract MIT cùng lớp phủ Welcome scrim đạt chuẩn.
- **Chuẩn Đọc 4 Lớp + Welcome Scrim:** kiểm toán bắt buộc bằng **WCAG 2.1** (blend qua `overlayRgb` & kiểm tra mọi stop của gradient, cộng kiểm định chữ Welcome qua `scrimOpacity`), **APCA 0.98G**, **Anti-Halation**, và **tách lớp thân thiện Deuteranopia / Night Light**.
- **Ảnh nền cá nhân an toàn (`set_wallpaper.py`) & Cứu theme có sẵn (`audit_repair.py`):** tự đo 3 vùng sáng (Sidebar 22%, Welcome giữa, Chat 78%), trích xuất cặp màu OKLCH dịu mắt (`C <= 0.145`), giữ nguyên gu màu của bạn trong `themes.json` và tự nâng độ đục/scrim vượt chuẩn AA.
- **Đóng gói 0 phụ thuộc ngoài:** toàn bộ script (kể cả phân tích PNG/SVG, trích màu OKLCH và preview live qua CDP loopback) dùng Python 3.10+ stdlib thuần — không Pillow, không Cargo, không `backdrop-filter`.

![Clearframe Swatches](docs/assets/swatches.svg)

*(Hình trên là SVG swatch & số đo WCAG/APCA được sinh tự động từ `themes/themes.json` bằng `tools/render_swatches.py`. Bạn có thể mở [Interactive Web Studio](https://vuloc080611.github.io/agy-readglass/) hoặc file cục bộ [docs/index.html](docs/index.html) để thử chuyển cả 7 preset, bật **Chat View / Welcome View**, chọn 3 hình nền SVG MIT có sẵn hoặc thả ảnh cá nhân, kéo thanh **Scrim Darkness**, nhấn **Match Accents** và xuất `pack.json` ngay lập tức.)*

---

## 7 Preset theo ca làm việc

| Preset | Ca làm việc | Dark / Light | Accent chính / phụ | Ornament / Wallpaper |
| --- | --- | --- | --- | --- |
| **Deep Ink** *(mặc định)* | Code tập trung nhiều giờ | Dark | `#e0a45a` / `#93a0b0` | Không |
| **Review Split** | Đọc diff & thread dài (User ấm, AI lạnh + tách độ sáng) | Dark | `#d4a574` / `#8aa4b8` | Không |
| **Lantern Hour** | Làm việc buổi tối, ánh sáng ấm giảm xanh | Dark | `#e8a15a` / `#c47a55` | `assets/lantern-mark.svg` |
| **Mekong Morning** | Ban ngày / phòng sáng, nền giấy ấm mực than | Light | `#1f6b45` / `#8d5a2b` | Không |
| **Screenshot Clean** | Quay video demo, chụp ảnh README, không glow | Dark | `#9aa3b2` / `#6b7280` | Không |
| **Delta Mint** | Một accent mint trầm trên nền than trung tính | Dark | `#3ecf8e` / `#8aa0b4` | Không |
| **Violet Dusk** | Đêm muộn có hình nền SVG + Welcome scrim đạt chuẩn | Dark | `#b794f4` / `#e295b3` | `assets/wallpapers/violet-mist.svg` |

### Bảng Contrast thực tế (chạy bằng `python tools/check_contrast.py --apca --strict-ergo`)

```text
Preset               Sidebar   AI Card    Modal   Bubble    Muted   Glow  APCA(AI)  Status
------------------------------------------------------------------------------------------
Deep Ink               15.71     15.48    15.22    14.54    10.38   0.14     -92.1    PASS
Review Split           15.24     15.04    14.96    11.43    11.63   0.10     -91.8    PASS
Lantern Hour           15.45     15.15    15.20    13.48    10.97   0.16     -91.7    PASS
Mekong Morning         15.52     17.00    17.07    15.42     7.05   0.12    +102.3    PASS
Screenshot Clean       15.54     15.30    15.53    13.82     9.42   0.06     -92.8    PASS
Delta Mint             16.14     15.91    16.07    14.78    10.14   0.14     -94.4    PASS
Violet Dusk            15.69     15.46    15.67    14.16    10.06   0.14     -93.0    PASS
```

---

## Cài đặt nhanh trong 3 bước (đã có `agy-theme`)

Nếu bạn đã cài sẵn engine Rust `agy-theme`:

1. **Sao chép trọn bộ preset** `themes/themes.json` (cùng `themes/assets/`) sang bản cài `agy-theme` của bạn — **hoặc** dùng script cài an toàn chỉ 1 preset lẻ (tự động sao chép kèm file `wallpaper`/`sticker` vào `assets/`):
   ```bash
   python tools/install_pack.py --pack themes/packs/violet-dusk.json --target <path-to-agy-theme>/themes.json --set-default
   ```
2. **Build trong thư mục engine `agy-theme`:**
   ```bash
   agy-theme build
   ```
3. **Mở lại Antigravity:** Quit hoàn toàn Antigravity (kể cả khay hệ thống) và mở lại từ shortcut đã gắn cờ `--remote-debugging-port=0`. Nhấn `Alt + Shift + T` để đổi qua lại giữa 7 preset.

> **Chưa có engine hay muốn thử nhanh không cài Rust?** Bạn có thể dùng `python tools/live_apply.py` (tiêm CSS + wallpaper qua CDP loopback `127.0.0.1` nếu Antigravity mở với `--remote-debugging-port`), hoặc cài đặt `agy-theme` từ repo [chinhzz108/antigravity-custom-theme-rust](https://github.com/chinhzz108/antigravity-custom-theme-rust). Clearframe không chứa engine Rust, không `Cargo.toml` và không sửa `app.asar`.

---

## Các tính năng nổi bật đi kèm

### 1. Cứu bộ theme wallpaper sẵn có (`audit_repair.py`)
```bash
python tools/audit_repair.py --input <path-to>/themes.json --in-place --fix
```

### 2. Gắn ảnh nền cá nhân, đo 3 vùng sáng & Sinh theme OKLCH
```bash
python tools/analyze_wallpaper.py path/to/wallpaper.png --mode dark
python tools/set_wallpaper.py --image path/to/my-bg.png --preset "Violet Dusk" --match-accents --in-place
python tools/scaffold_theme.py --name "Rainy Porch" --primary "#d4a574" --secondary "#8aa4b8" --output themes/packs/rainy-porch.json
```

### 3. Preview trực tiếp qua CDP Loopback (`live_apply.py` — Zero-Daemon)
```bash
python tools/live_apply.py --preset "Violet Dusk"
python tools/live_apply.py --clear
```

### 4. Đồng bộ màu cho Antigravity IDE (`export_ide_sync.py`)
```bash
python tools/export_ide_sync.py --preset "Deep Ink" --cvd-safe
python tools/doctor.py
```

### 5. Đổi preset theo ca làm việc, So sánh Preset & Xuất CSS/Tailwind
```bash
python tools/shift_preset.py --shift night --target <path-to>/themes.json
python tools/sync_packs.py --format mod-v2 --output dist/themes-mod-v2.json
python tools/diff_presets.py "Deep Ink" "Violet Dusk" --markdown
python tools/export_css_vars.py --all --format css --output dist/clearframe.css
python tools/export_css_vars.py "Deep Ink" --format tailwind
python tools/export_css_vars.py "Deep Ink" --format tokens-json --output dist/deep-ink.tokens.json
```

---

## Cài đặt Agent Skills cho Antigravity / Cursor / Claude Code

- Qua Antigravity Plugin CLI: `agy plugin install https://github.com/vuloc080611/agy-readglass`
- Qua `skills.sh` CLI: `npx skills add vuloc080611/agy-readglass`
- Hoặc copy thư mục `skills/clearframe-theme` (cùng `clearframe-audit`, `clearframe-ide-sync`) vào `.agents/skills/` hoặc `~/.gemini/antigravity/skills/`.

---

## Credit & Giấy phép

- Tương thích với engine **`agy-theme`** của [chinhzz108/antigravity-custom-theme-rust](https://github.com/chinhzz108/antigravity-custom-theme-rust) (viết lại bằng Rust từ [giakiet22102006/antigravity-custom-theme-skill](https://github.com/giakiet22102006/antigravity-custom-theme-skill)).
- Xem [SECURITY.md](./SECURITY.md), [CONTRIBUTING.md](./CONTRIBUTING.md), [CHANGELOG.md](./CHANGELOG.md), và [LICENSE](./LICENSE) (MIT).
