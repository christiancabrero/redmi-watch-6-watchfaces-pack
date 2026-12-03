# Xiaomi Redmi Watch 6 — 12 Custom Watch Faces Pack

> **Target Smartwatch:** **Xiaomi Redmi Watch 6** (`DeviceType 565` · HyperOS)
> **Native Screen Resolution:** **`432 × 514 px`** (AMOLED · Exact `101 px` Corner Radius)
> **Multi-Language Support (`ES / EN / FR / JP / CN`):** Watch faces with weekdays (`#01`–`#06`, `#09`, `#10`) embed **5 selectable on-watch language styles** (long-press watch face → **Edit** → switch between **Español, English, Français, 日本語, 中文**); `#07`, `#08`, `#11`, `#12` use 100% universal numeric layouts.
> **Included Binaries:** **12 independent `.face` watch faces**, each with **Normal Mode + Always On Display (AOD)** and unique Watchface IDs (`167220001` – `167220012`) so all 12 can be installed simultaneously without overwriting each other or any stock/other custom faces.

[![Latest Release](https://img.shields.io/github/v/release/christiancabrero/redmi-watch-6-watchfaces-pack?style=for-the-badge&logo=github&label=Download%20All%2012%20Faces%20.ZIP)](https://github.com/christiancabrero/redmi-watch-6-watchfaces-pack/releases/latest)
![Device](https://img.shields.io/badge/Device-Xiaomi%20Redmi%20Watch%206-FF6900?style=for-the-badge&logo=xiaomi&logoColor=white)
![Resolution](https://img.shields.io/badge/Resolution-432%20%C3%97%20514%20px-1F6FEB?style=for-the-badge)
![Languages](https://img.shields.io/badge/Multi--Language-ES%20%7C%20EN%20%7C%20FR%20%7C%20JP%20%7C%20CN-8957E5?style=for-the-badge)
![AOD](https://img.shields.io/badge/Always%20On%20Display-12%2F12%20Included-238636?style=for-the-badge)

![Xiaomi Redmi Watch 6 — 12 Custom Watch Faces Pack](screenshots/hero_showcase.png)

### Quick Navigation / Navegación Rápida

- **Download Complete 12-Face Pack (`.zip`):** [Latest GitHub Release (`v2.1.0`)](https://github.com/christiancabrero/redmi-watch-6-watchfaces-pack/releases/latest)
- **Visual Catalog & File Legends:** [Pack 1 (`#01`–`#06`)](#pack-1--watch-faces-0106) · [Pack 2 (`#07`–`#12`)](#pack-2--watch-faces-0712)
- **Installation Guides:** [🇪🇸 Español](#instalación-es) · [🇬🇧 English](#installation-en) · [🇫🇷 Français](#installation-fr) · [🇯🇵 日本語](#インストール手順-jp) · [🇨🇳 中文](#安装指南-cn)
- **Source & Recompilation:** [Build from Source](#build-from-source)

---

## Visual Catalog & Watch Face Legends

All 12 binaries are stored inside [`build/`](build/) and bundled together in the [Release `.zip` pack](https://github.com/christiancabrero/redmi-watch-6-watchfaces-pack/releases/latest). Every watch face below is shown in both **Normal Mode** (left) and **Always On Display / AOD Mode** (right), calibrated to the exact **`R = 101 px`** physical display corners of the Xiaomi Redmi Watch 6.

### Overview Boards (`#01`–`#12`)

![Watch Faces #01 to #03 Overview](screenshots/board_01_to_03.png)

![Watch Faces #04 to #06 Overview](screenshots/board_04_to_06.png)

![Watch Faces #07 to #09 Overview](screenshots/board_07_to_09.png)

![Watch Faces #10 to #12 Overview](screenshots/board_10_to_12.png)

---

## Pack 1 — Watch Faces `#01`–`#06`

### #01 Analog Luminous — `01_analog_luminous.face`

![#01 Analog Luminous — Normal & AOD](screenshots/wf_01_analog_luminous.png)

- **Compiled File:** [`build/01_analog_luminous.face`](build/01_analog_luminous.face)
- **Watchface ID:** `167220001` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Dial & Geometry:** True symmetric circular analog dial centered on the AMOLED screen, with 60 circular minute ticks, a luminous green **rounded-corner** inverted triangle at **12**, luminous horizontal pill markers at **3, 6, and 9**, and bold luminous green Arabic numerals (**1, 2, 4, 5, 7, 8, 10, 11**).
- **Symmetric Sub-Dials & Multi-Language:** Top battery circle (`0–100%`) with **green `%`** that automatically turns **red `%` below `10%`** (`0–9%`), mirroring the bottom weekday + day circle (**5 on-watch selectable languages: ES / EN / FR / JP / CN**).
- **Hands & AOD Behavior:** Moving hour, minute, and red sweep second hands in Normal Mode; **pure black AMOLED AOD removes the second hand** while preserving hour/minute hands and live circles.

---

### #02 Casio F-91W Fullscreen — `02_casio_f91w_fullscreen.face`

![#02 Casio F-91W Fullscreen — Normal & AOD](screenshots/wf_02_casio_f91w_fullscreen.png)

- **Compiled File:** [`build/02_casio_f91w_fullscreen.face`](build/02_casio_f91w_fullscreen.face)
- **Watchface ID:** `167220002` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Design:** Edge-to-edge Casio F-91W bezel with concentric cobalt blue (`R = 93 px`) and white (`R = 81 px`) perimeter lines hugging the exact `R = 101 px` Redmi Watch 6 screen corners.
- **Live Data:** `0–100%` 3-digit battery, month, year, weekday, day, and 7-segment `HH:MM:SS`.
- **Touch Shortcuts (Normal Mode):** Tap **`◄ LIGHT`** → **Flashlight** (`flashlight`); tap **`ALARM CHRONOGRAPH`** → **Alarm** (`alarm`).
- **AOD Behavior:** Pure `#000000` AMOLED LCD background with crisp white 7-segment numerals.

---

### #03 BIOS Setup Utility — `03_bios_setup_utility.face`

![#03 BIOS Setup Utility — Normal & AOD](screenshots/wf_03_bios_setup_utility.png)

- **Compiled File:** [`build/03_bios_setup_utility.face`](build/03_bios_setup_utility.face)
- **Watchface ID:** `167220003` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Design:** Classic retro PC BIOS Setup Utility with **Celsius (`°C`)** weather readout and live telemetry (`System Time`, `System Date`, `Day of Week`, `System BATT`, `Weather Temp`, `Steps Taken`, `Heart Rate`, `BT Status`).
- **4 Interactive Touch Zones (Normal Mode):** **`Advanced`** → Apps Launcher (`launcher`), **`Boot`** → Settings (`settings`), **`F1 Help`** → Flashlight (`flashlight`), **`F9 Save`** → Alarm (`alarm`).
- **AOD Behavior:** Pure `#000000` AMOLED terminal theme with phosphor green labels/borders and warm yellow/amber values.

---

### #04 Code Editor JSON — `04_code_editor_json.face`

![#04 Code Editor JSON — Normal & AOD](screenshots/wf_04_code_editor_json.png)

- **Compiled File:** [`build/04_code_editor_json.face`](build/04_code_editor_json.face)
- **Watchface ID:** `167220004` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Design:** Dark-theme IDE code editor (`watchface.json ×`) with compact left-aligned active tab flush to the left edge (`X = 0`), line numbers (`1`–`17`), and syntax-highlighted live JSON telemetry (`date`, `time`, `bpm`, `steps`, `dist`, `kcal`, `spo2`, `stress`, `temp`, `battery`, `charging`, `sleep`, `bt`).
- **AOD Behavior:** Pure `#000000` AMOLED black editor canvas with dimmed live syntax highlighting.

---

### #05 Apple Minimal HD — `05_apple_minimal_hd.face`

![#05 Apple Minimal HD — Normal & AOD](screenshots/wf_05_apple_minimal_hd.png)

- **Compiled File:** [`build/05_apple_minimal_hd.face`](build/05_apple_minimal_hd.face)
- **Watchface ID:** `167220005` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Design:** Supersampled HD vector Apple logo paired with SF Pro Bold `HH:MM` and red weekday + white day date.
- **Smart Low-Battery Alert (`< 10%` Only):** Displays a minimal red battery percentage (`0%`–`9%`) below the date **only when battery falls below 10%**; completely invisible from `10%` to `100%`.
- **AOD Behavior:** Razor-thin `#C8C8C8` vector Apple outline on pure `#000000` AMOLED black.

---

### #06 Casio World Time B&W — `06_casio_world_time_bw.face`

![#06 Casio World Time B&W — Normal & AOD](screenshots/wf_06_casio_world_time_bw.png)

- **Compiled File:** [`build/06_casio_world_time_bw.face`](build/06_casio_world_time_bw.face)
- **Watchface ID:** `167220006` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Design:** Monochrome black-and-white Casio World Time (AE-1200 inspired) with concentric `R = 91 px` outer frame and curved lower LCD panel (`R = 34 px`).
- **24-Hour Dynamic Dot-Matrix World Map (Madrid UTC+1):** 24 pre-computed hourly frames with a retro **halftone dot-matrix** day/night shadow sweeping across the globe calibrated to **Madrid CET (UTC+1)**.
- **Alarms, Data & Touch Shortcuts:** Upper-left live Alarms panel (`alarm` touch zone), upper-right World Map (`worldclock` touch zone), battery `0–100%`, `°C`, `BT`, full date, giant 7-seg `HH:MM:SS`, `STEPS`, and `BPM` with crisp vector heart.
- **AOD Behavior:** Full negative LCD inversion on pure `#000000` AMOLED black including inverted 24h dot-matrix map frames.

---

## Pack 2 — Watch Faces `#07`–`#12`

### #07 Audi TT Tachometer — `07_audi_tt_tachometer.face`

![#07 Audi TT Tachometer — Normal & AOD](screenshots/wf_07_audi_tt_tachometer.png)

- **Compiled File:** [`build/07_audi_tt_tachometer.face`](build/07_audi_tt_tachometer.face)
- **Watchface ID:** `167220007` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Design:** Audi TT instrument-cluster tachometer with 60 uniform perimeter ticks hugging the `R = 101 px` screen edge, right-side glowing redline (`3`–`5`), and mirror-symmetric slanted Audi numerals (`1`–`12`).
- **Hands & Instrument Cluster:** Luminous **red hour & minute needles** + crisp **white sweep second hand** in Normal Mode (omitted in AOD), topped by the iconic black/chrome Audi TT center hub cap.
- **Instrument Dash Readouts:** Separate upper Audi dash pill displaying live **`0–100%` battery** above the hub, paired with the metallic slanted **`TT`** emblem and compact lower dash pill displaying live **`dd-mm-yyyy` date** (100% universal numeric layout).

---

### #08 HAL 9000 — `08_hal_9000.face`

![#08 HAL 9000 — Normal & AOD](screenshots/wf_08_hal_9000.png)

- **Compiled File:** [`build/08_hal_9000.face`](build/08_hal_9000.face)
- **Watchface ID:** `167220008` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Dynamic Day/Night Optical Lens:** Compact `2001: A Space Odyssey` HAL 9000 red lens on pure `#000000` AMOLED black whose glow intensity dynamically shifts across 24 hours (dimmer crimson at night, richer during daytime).
- **AOD Mode (Sleep):** Attenuated crimson lens + softly dimmed `[HAL]` badge (solid light-gray fill, black `HAL` letters) paired with live **4-digit left-justified `HHMM` time without colon `:`** (`0000`–`2359`).
- **Normal Mode (Awake):** The HAL 9000 lens **flares brightly** with fiery red-orange-yellow glow and chrome reflections while the pure white badge transforms cleanly into **`[HAL][9000]`**.

---

### #09 Energy Star BIOS — `09_energy_star_bios.face`

![#09 Energy Star BIOS — Normal & AOD](screenshots/wf_09_energy_star_bios.png)

- **Compiled File:** [`build/09_energy_star_bios.face`](build/09_energy_star_bios.face)
- **Watchface ID:** `167220009` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Design:** Authentic retro Award Modular BIOS POST boot screen on pure `#000000` AMOLED black featuring the classic yellow/green **Energy Star (`EPA POLLUTION PREVENTER`)** logo aligned in the top-right corner and `Copyright (C) 1992-2026` with Redmi Watch 6 hardware specs (`HyperOS ARM Core`, `2.07" AMOLED`, `432x514 60Hz`).
- **AOD Mode:** Minimal battery-saving BIOS readout with **uniform-size live Time (`HH:MM`) & Date (`WD DD/MM/YYYY`)** plus Battery `%`.
- **Normal Mode (Awake):** Full live BIOS POST telemetry (`System Time`, `System Date`, `Battery Power`, `Pedometer Steps`, `Heart Rate BPM`, `Weather Temp °C`, `SpO2`, and `BT`).

---

### #10 American Megatrends (AMI) BIOS — `10_ami_bios.face`

![#10 AMI BIOS — Normal & AOD](screenshots/wf_10_ami_bios.png)

- **Compiled File:** [`build/10_ami_bios.face`](build/10_ami_bios.face)
- **Watchface ID:** `167220010` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Design:** Classic retro **AMIBIOS** POST screen on pure `#000000` AMOLED black featuring the official red-striped triangle **American Megatrends** logo aligned in the top-left corner and `AMIBIOS (C) 1992-2026` with Redmi Watch 6 hardware specs.
- **AOD Mode:** Compact terminal screen with attenuated AMI logo and **uniform-size live Time (`HH:MM`) & Date (`WD DD/MM/YYYY`)** plus Battery `%`.
- **Normal Mode (Awake):** Full AMI POST hardware & live sensor scan (`BIOS Time`, `BIOS Date`, `PWR Battery`, `IMU Steps`, `PPG Pulse`, `ENV Temp °C`, `SpO2`, and `BT ONLINE/OFFLINE`).

---

### #11 Terminator / Cyberdyne — `11_terminator_cyberdyne.face`

![#11 Terminator / Cyberdyne — Normal & AOD](screenshots/wf_11_terminator_cyberdyne.png)

- **Compiled File:** [`build/11_terminator_cyberdyne.face`](build/11_terminator_cyberdyne.face)
- **Watchface ID:** `167220011` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Design:** Pure `#000000` AMOLED black watch face set in the authentic **`Terminator Real NFI`** typeface, with live `HH:MM` digits **locked to the exact same `(X, Y)` coordinates** across AOD and Normal transitions.
- **AOD Mode (Sleep):** Reveals **only the attenuated right mechanical half** of the T-800 endoskeleton with its glowing red cybernetic eye + dimmed `HH:MM` + **`T800`** directly below.
- **Normal Mode (Awake):** Snaps to the **full half-human / half-T-800 portrait** in crisp white + glowing red eye while revealing the official **Cyberdyne Systems** logo adapted in landscape format (red triangle left, left-justified `CYBERDYNE / SYSTEMS` right) plus live **`0–100%` battery** centered cleanly underneath (awake only).

---

### #12 Aperture Laboratories — `12_aperture_laboratories.face`

![#12 Aperture Laboratories — Normal & AOD](screenshots/wf_12_aperture_laboratories.png)

- **Compiled File:** [`build/12_aperture_laboratories.face`](build/12_aperture_laboratories.face)
- **Watchface ID:** `167220012` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Dual Rhomboid Perimeter Progress Rings:** Two adjacent polygonal **rhomboid-segment rings** hug the exact `R = 101 px` Redmi Watch 6 screen contour clockwise from 12 o'clock in both Normal and AOD — outer **Portal Blue (`#00A8FF`)** tracking **Hours** and inner **Portal Orange (`#FF7A00`)** tracking **Minutes**.
- **AOD Mode (Sleep):** Both live rhomboid perimeter rings framing the official horizontal **Aperture Laboratories** logo in attenuated white centered on pure `#000000` AMOLED black.
- **Normal Mode (Awake):** Keeps both live perimeter rings and reveals the **Aperture Specimen Label ("Etiquetado")** interface: centered HD **Aperture Laboratories** logo with Portal Blue 8-blade shutter, perfectly baseline-aligned **`TEST SUBJECT #HH:MM`** live clock pill, universal numeric lab telemetry (`DATE DD/MM/YYYY`, `BATT`, `STEP`, `PULSE`), white-on-black barcode, and **`PROPERTY OF APERTURE LABORATORIES`**.

---

## Instalación (ES)

Compatible exclusivamente con **Xiaomi Redmi Watch 6 (`432 × 514 px`, HyperOS)**.

### Opción recomendada — Gadgetbridge (Android)

1. Descarga el pack completo desde [Releases (`v2.1.0`)](https://github.com/christiancabrero/redmi-watch-6-watchfaces-pack/releases/latest) y descomprime el `.zip`, o descarga individualmente cualquier archivo `.face` desde la carpeta [`build/`](build/).
2. Abre **Gadgetbridge** en tu teléfono Android (con tu **Xiaomi Redmi Watch 6** emparejado).
3. Busca el archivo `.face` en tu gestor de archivos y ábrelo con **Gadgetbridge** (o pulsa el menú del reloj en Gadgetbridge → **Instalar / Firmware & Esferas** → selecciona el `.face`).
4. Confirma la transferencia y espera unos segundos hasta que la esfera aparezca instalada en el reloj.
5. Gracias a los IDs únicos (`167220001`–`167220012`), puedes tener las **12 esferas instaladas a la vez** sin que se sobrescriban entre sí.

### Opción alternativa y consejo AOD

1. También puedes instalar los archivos `.face` con herramientas compatibles con HyperOS `DeviceType 565` (por ejemplo, Mi Fitness Mod).
2. Activa **Pantalla siempre activa (AOD)** en los ajustes del reloj seleccionando **Seguir estilo de esfera** para disfrutar del modo AOD personalizado de cada diseño (especialmente HAL 9000, Terminator y Aperture Laboratories).

---

## Installation (EN)

Built exclusively for **Xiaomi Redmi Watch 6 (`432 × 514 px`, HyperOS)**.

### Recommended Method — Gadgetbridge (Android)

1. Download the full 12-face pack from [Releases (`v2.1.0`)](https://github.com/christiancabrero/redmi-watch-6-watchfaces-pack/releases/latest) and extract the `.zip`, or download any individual `.face` binary from [`build/`](build/).
2. Open **Gadgetbridge** on your Android phone with your **Xiaomi Redmi Watch 6** paired.
3. Tap the `.face` file in your file manager and choose **Open with Gadgetbridge** (or open your watch's menu inside Gadgetbridge → **Install** → pick the `.face` file).
4. Confirm installation and wait a few seconds for the transfer to complete.
5. Because every binary uses a distinct ID (`167220001`–`167220012`), all **12 watch faces can coexist simultaneously** on your watch.

### AOD Tip

- In your watch settings under **Always-on display**, set the AOD style to **Follow watch face** so each watch face displays its dedicated AMOLED AOD mode (essential for the HAL 9000, Terminator, and Aperture Laboratories wake transitions).

---

## Installation (FR)

Conçu exclusivement pour la **Xiaomi Redmi Watch 6 (`432 × 514 px`, HyperOS)**.

### Méthode recommandée — Gadgetbridge (Android)

1. Téléchargez le pack complet depuis [Releases (`v2.1.0`)](https://github.com/christiancabrero/redmi-watch-6-watchfaces-pack/releases/latest) et décompressez le `.zip`, ou téléchargez individuellement un fichier `.face` dans [`build/`](build/).
2. Ouvrez **Gadgetbridge** sur votre smartphone Android (avec votre **Xiaomi Redmi Watch 6** appairée).
3. Ouvrez le fichier `.face` depuis votre gestionnaire de fichiers avec **Gadgetbridge** (ou menu de la montre → **Installer** → sélectionnez le fichier `.face`).
4. Confirmez le transfert et patientez quelques secondes.
5. Grâce aux identifiants uniques (`167220001`–`167220012`), les **12 cadrans peuvent être installés en même temps** sans s'écraser.

### Astuce AOD

- Dans les paramètres de la montre (**Écran toujours activé / AOD**), choisissez **Suivre le style du cadran** pour profiter du mode AMOLED AOD dédié à chaque cadran.

---

## インストール手順 (JP)

**Xiaomi Redmi Watch 6（`432 × 514 px`・HyperOS）専用**のカスタムウォッチフェイスパック（全12種）です。

### 推奨方法 — Gadgetbridge（Android）

1. [Releases（`v2.1.0`）](https://github.com/christiancabrero/redmi-watch-6-watchfaces-pack/releases/latest) から `.zip` パックをダウンロードして解凍するか、[`build/`](build/) フォルダから好みの `.face` ファイルを個別にダウンロードします。
2. **Xiaomi Redmi Watch 6** とペアリング済みの Android スマホで **Gadgetbridge** を起動します。
3. ファイルマネージャーから `.face` ファイルをタップし **Gadgetbridge** で開く（または Gadgetbridge 内の時計メニュー → **インストール** から `.face` を選択）して転送を実行します。
4. 数秒待つとウォッチに反映されます。
5. すべてのファイルに固有 ID（`167220001`〜`167220012`）を割り当てているため、**12種類すべてを同時にインストール可能**です。

### 常時表示（AOD）設定

- ウォッチ本体の設定 → **常時表示ディスプレイ（AOD）** で「**ウォッチフェイスに合わせる**」を選択すると、各デザイン専用の AMOLED AOD が有効になります。

---

## 安装指南 (CN)

本合集专为 **Xiaomi Redmi Watch 6（`432 × 514 px`，HyperOS）** 定制编译，共包含 **12 款独立表盘**。

### 推荐方式 — Gadgetbridge（Android）

1. 前往 [Releases（`v2.1.0`）](https://github.com/christiancabrero/redmi-watch-6-watchfaces-pack/releases/latest) 下载完整 `.zip` 表盘包并解压，或在 [`build/`](build/) 目录中单独下载任意 `.face` 文件。
2. 在已配对 **Xiaomi Redmi Watch 6** 的 Android 手机上打开 **Gadgetbridge**。
3. 在文件管理器中点击 `.face` 文件并选择使用 **Gadgetbridge** 打开（或在 Gadgetbridge 设备菜单中选择 **安装** 并选取 `.face` 文件）。
4. 确认传输并等待几秒钟即可自动同步至手表。
5. 全部 12 款表盘均采用独立 ID（`167220001`–`167220012`），**可同时安装共存**，互不覆盖。

### 息屏显示（AOD）提示

- 请在手表设置 → **息屏显示（AOD）** 中选择 **跟随表盘样式**，以启用每款表盘专属的纯黑 AMOLED AOD 模式。

---

## Build from Source

All 12 watch faces and GitHub showcase screenshots are generated reproducibly by [`compile_pack.py`](compile_pack.py) + [`pack2_builders.py`](pack2_builders.py):

- **Requirements:** Python 3.10+, `Pillow`, `numpy`, `resvg-py`, and Mono (`mono`) on macOS/Linux (or native .NET on Windows) together with the Xiaomi EasyFace `Compiler_v423.exe` toolchain placed in `./tools/` (not redistributed in this public repo).
- **Run full compilation:**

```bash
python3 compile_pack.py
```

The script renders all vector/bitmap assets (Normal + AOD) calibrated to `R = 101 px`, writes UTF-16 `.fprj` XML definitions for `DeviceType="565"`, compiles all 12 `.face` binaries into `build/`, verifies their binary headers (`Faces=2`, `AOD=True`, unique IDs `167220001`–`167220012`), and regenerates all preview boards in `screenshots/`.

---

## License & Disclaimer

- Non-commercial personal watch face project created for the **Xiaomi Redmi Watch 6**.
- All brand names, logos, films, games, and retro designs referenced (Casio, Apple, BIOS, Audi TT, HAL 9000, Energy Star, American Megatrends, Terminator / Cyberdyne, Aperture Laboratories / Portal) belong to their respective owners and are used purely as non-commercial fan-made tribute watch faces.
