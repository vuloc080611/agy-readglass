# Clearframe (`agy-readglass`)

> Theme kính cho Antigravity theo ca làm việc — chữ vẫn đọc rõ cả buổi.
>
> *Work-session glass themes for Antigravity, contrast-verified for 8-hour readability.*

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
Bạn thích ảnh nền hiện tại nhưng sidebar/AI card hoặc màn hình Welcome không đọc được? Chạy kiểm toán & sửa tối thiểu (tự hiệu chỉnh `scrimOpacity` và tạo file `.bak`):
```bash
python tools/audit_repair.py --input <path-to>/themes.json --in-place --fix
```

### 2. Gắn ảnh nền cá nhân, đo 3 vùng sáng & Sinh theme OKLCH
```bash
# Đo 3 vùng sáng (Sidebar 22% / Welcome giữa / Chat 78%) của ảnh PNG/BMP/PPM/SVG và gợi ý accent
python tools/analyze_wallpaper.py path/to/wallpaper.png --mode dark

# Gắn ảnh nền cá nhân an toàn vào preset, tự tính scrimOpacity và khớp accent OKLCH (C <= 0.145)
python tools/set_wallpaper.py --image path/to/my-bg.png --preset "Violet Dusk" --match-accents --in-place

# Hoặc dùng 1 trong 3 hình nền SVG MIT có sẵn:
# themes/assets/wallpapers/{violet-mist.svg, amber-horizon.svg, paper-sage.svg}

# Sinh một preset mới dịu mắt trên không gian màu OKLCH và tự vượt cổng AA
python tools/scaffold_theme.py --name "Rainy Porch" --primary "#d4a574" --secondary "#8aa4b8" --output themes/packs/rainy-porch.json
```

### 3. Preview trực tiếp qua CDP Loopback (`live_apply.py` — Zero-Daemon)
Áp thử preset + ảnh nền + radial Welcome scrim trực tiếp lên Antigravity đang bật `--remote-debugging-port` qua `127.0.0.1` (chỉ chèn `<style id="clearframe-live-style">`, không bật `Page.setBypassCSP`, không sửa `app.asar`):
```bash
python tools/live_apply.py --preset "Violet Dusk"
# Gỡ lớp style live bất cứ lúc nào:
python tools/live_apply.py --clear
```

### 4. Đồng bộ màu cho Antigravity IDE (`export_ide_sync.py`)
Tạo block `"workbench.colorCustomizations"` khớp màu với chat card, tự động nâng độ rõ scrollbar (`>= 3:1`) và hỗ trợ `--cvd-safe` (diff Xanh lam / Hổ phách cho người khiếm khuyết sắc giác):
```bash
python tools/export_ide_sync.py --preset "Deep Ink" --cvd-safe
# Hoặc kiểm tra đường dẫn settings chuẩn của Antigravity (chỉ đọc):
python tools/doctor.py
```

### 5. Đổi preset theo ca làm việc & Hỗ trợ định dạng `mod-v2`
```bash
# Tự chọn Mekong Morning (sáng) / Deep Ink (chiều) / Lantern Hour (tối) hoặc chỉ định --shift
python tools/shift_preset.py --shift night --target <path-to>/themes.json

# Xuất định dạng cho antigravity-custom-theme-mod (defaultTheme + presets)
python tools/sync_packs.py --format mod-v2 --output dist/themes-mod-v2.json
```

---

## Cài đặt Agent Skills cho Antigravity / Cursor / Claude Code

Repo cung cấp 3 skill độc lập đặt trong `skills/`:
- `clearframe-theme`: Chọn preset theo ca làm việc hoặc tạo theme mới từ ảnh/mood qua cổng AA/APCA.
- `clearframe-audit`: Kiểm toán và sửa lỗi đọc trên bất kỳ file `themes.json` nào.
- `clearframe-ide-sync`: Xuất cấu hình màu editor, tabs, terminal, scrollbar và diff khớp preset.

**Cách cài:**
- Qua Antigravity Plugin CLI: `agy plugin install https://github.com/vuloc080611/agy-readglass`
- Qua `skills.sh` CLI: `npx skills add vuloc080611/agy-readglass`
- Hoặc copy thư mục `skills/clearframe-theme` (cùng `clearframe-audit`, `clearframe-ide-sync`) vào `.agents/skills/` hoặc `~/.gemini/antigravity/skills/`.

**Ví dụ prompt:**
- *"Đổi sang preset Review Split để đọc thread và diff rõ hơn."*
- *"Làm cho tôi một theme buổi sáng từ ảnh này nhưng bắt buộc đạt WCAG AA."*
- *"Kiểm tra và sửa file `themes.json` hiện tại giúp tôi giữ nguyên wallpaper mà đọc được sidebar."*

---

## Ảnh chụp thực tế trên Antigravity

*(Khu vực này dành cho ảnh chụp màn hình thật sau khi áp theme trực tiếp bằng `agy-theme build` trên Antigravity. Clearframe không gắn nhãn mockup HTML/SVG là ảnh chụp app thật.)*

---

## Credit & Giấy phép

- Engine tiêm giao diện qua Chrome DevTools Protocol (CDP) tương thích với **`agy-theme`** của [chinhzz108/antigravity-custom-theme-rust](https://github.com/chinhzz108/antigravity-custom-theme-rust) (viết lại bằng Rust từ dự án gốc [giakiet22102006/antigravity-custom-theme-skill](https://github.com/giakiet22102006/antigravity-custom-theme-skill)).
- **Clearframe** chỉ sở hữu các preset theo ca làm việc, bộ công cụ kiểm định/sinh màu/preview CDP loopback, các SVG gốc (`themes/assets/lantern-mark.svg`, `themes/assets/wallpapers/*.svg`), Web Studio và các `SKILL.md` trong repo này.
- Xem [SECURITY.md](./SECURITY.md) về chính sách bảo mật loopback/no-asar, [CONTRIBUTING.md](./CONTRIBUTING.md) để đóng góp preset mới và [CHANGELOG.md](./CHANGELOG.md) cho lịch sử phiên bản.
- Giấy phép: [MIT License](./LICENSE).

---

## English Overview

**Clearframe (`agy-readglass`)** is a work-session glass theme pack, readability gate, wallpaper toolkit, and multi-skill suite for Google Antigravity (`agy-theme` compatible). Built on a **Zero-Daemon Hybrid** architecture (no `app.asar` binary patches, no background daemon), every preset passes a 4-layer readability gate (**WCAG 2.1 AA/AAA** across all gradient stops over `overlayRgb` + Welcome `scrimOpacity`, **APCA 0.98G** telemetry, **anti-halation** dark-mode checks, and **Deuteranopia / Night Light** separation).

### Quickstart (3 Steps)
1. Copy `themes/themes.json` (with `themes/assets/`) to your `agy-theme` directory, or merge a single pack (including referenced wallpaper/sticker assets) via `python tools/install_pack.py --pack themes/packs/violet-dusk.json --target <agy-theme>/themes.json --set-default`.
2. Run `agy-theme build` inside your `agy-theme` engine folder — or preview live via loopback CDP (`127.0.0.1`) with `python tools/live_apply.py --preset "Violet Dusk"` (`--clear` to remove).
3. Fully quit Antigravity (including tray) and relaunch using a shortcut with `--remote-debugging-port=0`.

### Included Tools & Skills (Python Stdlib Only)
- **Interactive Preview Studio v2:** Try live at [vuloc080611.github.io/agy-readglass](https://vuloc080611.github.io/agy-readglass/) or open `docs/index.html` locally to switch all 7 presets, toggle `Chat View | Welcome View`, pick any of the 3 bundled MIT SVG wallpapers or drop your own image, adjust `Scrim Darkness`, click `Match Accents` (OKLCH), toggle CVD/Night Light filters, and export `pack.json`.
- **Attach Custom Wallpapers & Rescue Existing Themes:** `python tools/set_wallpaper.py --image my-bg.png --preset "Violet Dusk" --match-accents --in-place` (3-zone probe + OKLCH `C <= 0.145` palette match + `.bak` backup) and `python tools/audit_repair.py --input themes.json --in-place --fix`.
- **OKLCH Theme Scaffolder, Shift & IDE Sync:** `tools/scaffold_theme.py`, `tools/analyze_wallpaper.py`, `tools/shift_preset.py`, `tools/export_ide_sync.py`, `tools/doctor.py`, and `--format mod-v2` via `tools/sync_packs.py`.
- **Skills & Security:** Install `skills/clearframe-theme`, `skills/clearframe-audit`, and `skills/clearframe-ide-sync` via `agy plugin install https://github.com/vuloc080611/agy-readglass` or `npx skills add vuloc080611/agy-readglass`. See [SECURITY.md](./SECURITY.md), [CONTRIBUTING.md](./CONTRIBUTING.md) & [CHANGELOG.md](./CHANGELOG.md).
