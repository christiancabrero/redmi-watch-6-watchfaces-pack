# Xiaomi Redmi Watch 6 — 6 Custom Watch Faces Pack

> **Target Smartwatch:** **Xiaomi Redmi Watch 6** (`DeviceType 565` · HyperOS)
> **Native Screen Resolution:** **`432 × 514 px`** (AMOLED · Exact `101 px` Corner Radius)
> **Included Binaries:** **6 independent `.face` watch faces**, each with **Normal Mode + Always On Display (AOD)** and unique Watchface IDs (`167220001` – `167220006`) so all 6 can be installed simultaneously without overwriting each other or any stock/other custom faces.

[![Latest Release](https://img.shields.io/github/v/release/christiancabrero/redmi-watch-6-watchfaces-pack?style=for-the-badge&logo=github&label=Download%20All%206%20Faces%20.ZIP)](https://github.com/christiancabrero/redmi-watch-6-watchfaces-pack/releases/latest)
![Device](https://img.shields.io/badge/Device-Xiaomi%20Redmi%20Watch%206-FF6900?style=for-the-badge&logo=xiaomi&logoColor=white)
![Resolution](https://img.shields.io/badge/Resolution-432%20%C3%97%20514%20px-1F6FEB?style=for-the-badge)
![AOD](https://img.shields.io/badge/Always%20On%20Display-6%2F6%20Included-238636?style=for-the-badge)

![Xiaomi Redmi Watch 6 — 6 Custom Watch Faces Pack](screenshots/hero_showcase.png)

### Quick Navigation / Navegación Rápida

- **Download Complete Pack (`.zip`):** [Latest GitHub Release (`v1.1.0`)](https://github.com/christiancabrero/redmi-watch-6-watchfaces-pack/releases/latest)
- **Visual Catalog & File Legends:** [Watch Faces #01–#06](#visual-catalog--watch-face-legends)
- **Installation Guides:** [🇪🇸 Español](#instalación-es) · [🇬🇧 English](#installation-en) · [🇫🇷 Français](#installation-fr) · [🇯🇵 日本語](#インストール手順-jp) · [🇨🇳 中文](#安装指南-cn)
- **Source & Recompilation:** [Build from Source](#build-from-source)

---

## Visual Catalog & Watch Face Legends

All 6 binaries are stored inside [`build/`](build/) and bundled together in the [Release `.zip` pack](https://github.com/christiancabrero/redmi-watch-6-watchfaces-pack/releases/latest). Every watch face below is shown in both **Normal Mode** (left) and **Always On Display / AOD Mode** (right).

### Overview Boards (#01–#03 & #04–#06)

![Watch Faces #01 to #03 Overview](screenshots/board_01_to_03.png)

![Watch Faces #04 to #06 Overview](screenshots/board_04_to_06.png)

---

### #01 Analog Luminous — `01_analog_luminous.face`

![#01 Analog Luminous — Normal & AOD](screenshots/wf_01_analog_luminous.png)

- **Compiled File:** [`build/01_analog_luminous.face`](build/01_analog_luminous.face)
- **Watchface ID:** `167220001` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Dial & Geometry:** True symmetric circular analog dial centered on the Redmi Watch 6 AMOLED screen, with 60 circular minute ticks, a luminous green inverted triangle at **12**, luminous horizontal pill markers at **3, 6, and 9**, and bold luminous green Arabic numerals (**1, 2, 4, 5, 7, 8, 10, 11**).
- **Symmetric Sub-Dials:**
  - **Top Circle (Battery):** Displays live `0–100%` battery with a **green `%`** symbol above the digits; automatically turns **red `%`** when battery drops **below `10%`** (`0–9%`).
  - **Bottom Circle (Date):** Mirrors the top circle with live Spanish weekday (`LU`–`DO`) and day of the month.
- **Hands & AOD Behavior:** Moving hour, minute, and red sweep second hands in Normal Mode; **pure black AMOLED AOD removes the second hand** to maximize battery life while retaining crisp hour/minute hands and live battery/date circles.

---

### #02 Casio F-91W Fullscreen — `02_casio_f91w_fullscreen.face`

![#02 Casio F-91W Fullscreen — Normal & AOD](screenshots/wf_02_casio_f91w_fullscreen.png)

- **Compiled File:** [`build/02_casio_f91w_fullscreen.face`](build/02_casio_f91w_fullscreen.face)
- **Watchface ID:** `167220002` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Design:** Edge-to-edge full-screen Casio F-91W bezel featuring the iconic cobalt blue and crisp white perimeter lines hugging the exact rounded corners (`border-radius`) of the Xiaomi Redmi Watch 6.
- **Live Data:** Full `0–100%` 3-digit battery readout, month (`MM`), year (`YYYY`), weekday (`LU`–`DO`), day (`DD`), and authentic 7-segment `HH:MM:SS` digital clock.
- **Touch Shortcuts (Normal Mode):**
  - Tap **`◄ LIGHT`** → opens **Flashlight** (`flashlight`).
  - Tap **`ALARM CHRONOGRAPH`** → opens **Alarm** (`alarm`).
- **AOD Behavior:** Pure `#000000` AMOLED background inside the LCD frame with bright high-contrast white 7-segment numerals.

---

### #03 BIOS Setup Utility — `03_bios_setup_utility.face`

![#03 BIOS Setup Utility — Normal & AOD](screenshots/wf_03_bios_setup_utility.png)

- **Compiled File:** [`build/03_bios_setup_utility.face`](build/03_bios_setup_utility.face)
- **Watchface ID:** `167220003` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Design:** Classic retro PC BIOS Setup Utility adapted to the Redmi Watch 6 screen with crisp monospace typography and **Celsius (`°C`)** weather readout.
- **Live System Telemetry:** `System Time` (`HH:MM:SS`), `System Date` (`DD/MM/YYYY`), `Day of Week` (full weekday), `System BATT` (`0–100%`), `Weather Temp` (`°C`), `Steps Taken`, `Heart Rate` (`BPM`), and `BT Status` (`ONLINE` / `OFFLINE`).
- **4 Interactive Touch Zones (Normal Mode):**
  - Tap **`Advanced`** → opens the **Apps Menu / Launcher** (`launcher`).
  - Tap **`Boot`** → opens **Settings / System Options** (`settings`).
  - Tap **`F1 Help`** → opens **Flashlight** (`flashlight`).
  - Tap **`F9 Save`** → opens **Alarm** (`alarm`).
- **AOD Behavior:** Pure `#000000` AMOLED terminal theme using phosphor green labels/frames and warm amber/yellow live values.

---

### #04 Code Editor JSON — `04_code_editor_json.face`

![#04 Code Editor JSON — Normal & AOD](screenshots/wf_04_code_editor_json.png)

- **Compiled File:** [`build/04_code_editor_json.face`](build/04_code_editor_json.face)
- **Watchface ID:** `167220004` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Design:** Dark-theme IDE code editor (`watchface.json ×`) with line numbers (`1`–`17`), syntax highlighting, and a full-width top-left active tab flush to the left edge (`X=0`) while keeping the tab title safely clear of the curved display corner.
- **Live JSON Telemetry:**
  - `"date"` (`WD DD/MM/YYYY`), `"time"` (`HH:MM:SS`)
  - `"stats"`: `"bpm"` (Heart Rate), `"steps"`, `"dist"` (`km`), `"kcal"` (Calories), `"spo2"` (`%`), `"stress"`
  - `"temp"` (`°C`), `"battery"` (`0–100%`), `"charging"` (`true`/`false`), `"sleep"` (Sleep Score), `"bt"` (`true`/`false`)
- **AOD Behavior:** Switches the editor canvas to pure `#000000` AMOLED black while preserving dimmed syntax-highlighted live telemetry.

---

### #05 Apple Minimal HD — `05_apple_minimal_hd.face`

![#05 Apple Minimal HD — Normal & AOD](screenshots/wf_05_apple_minimal_hd.png)

- **Compiled File:** [`build/05_apple_minimal_hd.face`](build/05_apple_minimal_hd.face)
- **Watchface ID:** `167220005` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Design:** Ultra-crisp 4× supersampled vector Apple logo paired with clean SF Pro Bold typography (`HH:MM`) and red weekday + white day date below.
- **Smart Low-Battery Indicator (`< 10%` Only):** Displays a minimal red battery percentage (`0%`–`9%`) centered directly underneath the date **only when battery falls below 10%**; remains completely invisible from `10%` to `100%` to preserve the pure minimalist look.
- **AOD Behavior:** Replaces the solid white logo with a razor-thin `#C8C8C8` vector outline on pure `#000000` AMOLED black with gently dimmed numerals (and preserves the `<10%` red battery alert).

---

### #06 Casio World Time B&W — `06_casio_world_time_bw.face`

![#06 Casio World Time B&W — Normal & AOD](screenshots/wf_06_casio_world_time_bw.png)

- **Compiled File:** [`build/06_casio_world_time_bw.face`](build/06_casio_world_time_bw.face)
- **Watchface ID:** `167220006` · **Resolution:** `432 × 514 px` (`DeviceType 565`)
- **Design:** Monochrome black-and-white Casio World Time (AE-1200 "Casio Royale" inspired) engineered natively for the `432 × 514 px` rounded screen.
- **24-Hour Dynamic Dot-Matrix Day/Night World Map (Madrid UTC+1):** Features 24 pre-computed hourly frames using a retro **halftone dot-matrix (`entramado de puntitos`)** shadow overlay that sweeps continuously across the globe based on your watch's hour calibrated to **Madrid CET (UTC+1)**.
- **Alarms & Full Data Layout:** Replaces the analog sub-dial with an **Alarms Panel** displaying your live next alarm (`AL1 HH:MM`) plus top telemetry bar (`0–100%` battery, `°C` temperature, `BT` status), full date (`WD DD-MM-YYYY`), giant 7-segment `HH:MM:SS`, `STEPS`, and `BPM` with a sharp vector heart icon.
- **Touch Shortcuts (Normal Mode):**
  - Tap the **Alarms Panel** (top-left) → opens **Alarm** (`alarm`).
  - Tap the **World Map** (top-right) → opens **World Clock** (`worldclock`).
- **AOD Behavior:** Full high-contrast negative LCD inversion on pure `#000000` AMOLED black, including inverted 24-hour dot-matrix world map frames.

---

## Instalación (ES)

Compatible exclusivamente con **Xiaomi Redmi Watch 6 (`432 × 514 px`, HyperOS)**.

### Opción recomendada — Gadgetbridge (Android)

1. Descarga el pack completo desde [Releases (`v1.1.0`)](https://github.com/christiancabrero/redmi-watch-6-watchfaces-pack/releases/latest) y descomprime el `.zip`, o descarga individualmente cualquier archivo `.face` desde la carpeta [`build/`](build/).
2. Abre **Gadgetbridge** en tu teléfono Android (con tu **Xiaomi Redmi Watch 6** emparejado).
3. Busca el archivo `.face` en tu gestor de archivos y ábrelo con **Gadgetbridge** (o pulsa el menú del reloj en Gadgetbridge → **Instalar / Firmware & Esferas** → selecciona el `.face`).
4. Confirma la transferencia y espera unos segundos hasta que la esfera aparezca instalada en el reloj.
5. Gracias a los IDs únicos (`167220001`–`167220006`), puedes tener las **6 esferas instaladas a la vez** sin que se sobrescriban entre sí.

### Opción alternativa — Mi Fitness Mod / Herramientas de terceros

1. También puedes instalar los archivos `.face` con herramientas compatibles con el formato HyperOS `DeviceType 565` (por ejemplo, Mi Fitness Mod o Watchface Installer para Redmi Watch 6).
2. Activa **Pantalla siempre activa (AOD)** en los ajustes del reloj seleccionando **Seguir estilo de esfera** para disfrutar del modo AOD personalizado de cada diseño.

---

## Installation (EN)

Built exclusively for **Xiaomi Redmi Watch 6 (`432 × 514 px`, HyperOS)**.

### Recommended Method — Gadgetbridge (Android)

1. Download the full pack from [Releases (`v1.1.0`)](https://github.com/christiancabrero/redmi-watch-6-watchfaces-pack/releases/latest) and extract the `.zip`, or download any individual `.face` binary from [`build/`](build/).
2. Open **Gadgetbridge** on your Android phone with your **Xiaomi Redmi Watch 6** paired.
3. Tap the `.face` file in your file manager and choose **Open with Gadgetbridge** (or open your watch's menu inside Gadgetbridge → **Install** → pick the `.face` file).
4. Confirm installation and wait a few seconds for the transfer to complete.
5. Because every binary uses a distinct ID (`167220001`–`167220006`), all **6 watch faces can coexist simultaneously** on your watch.

### AOD Tip

- In your watch settings under **Always-on display**, set the AOD style to **Follow watch face** so each watch face displays its dedicated AMOLED AOD mode.

---

## Installation (FR)

Conçu exclusivement pour la **Xiaomi Redmi Watch 6 (`432 × 514 px`, HyperOS)**.

### Méthode recommandée — Gadgetbridge (Android)

1. Téléchargez le pack complet depuis [Releases (`v1.1.0`)](https://github.com/christiancabrero/redmi-watch-6-watchfaces-pack/releases/latest) et décompressez le `.zip`, ou téléchargez individuellement un fichier `.face` dans [`build/`](build/).
2. Ouvrez **Gadgetbridge** sur votre smartphone Android (avec votre **Xiaomi Redmi Watch 6** appairée).
3. Ouvrez le fichier `.face` depuis votre gestionnaire de fichiers avec **Gadgetbridge** (ou menu de la montre → **Installer** → sélectionnez le fichier `.face`).
4. Confirmez le transfert et patientez quelques secondes.
5. Grâce aux identifiants uniques (`167220001`–`167220006`), les **6 cadrans peuvent être installés en même temps** sans s'écraser.

### Astuce AOD

- Dans les paramètres de la montre (**Écran toujours activé / AOD**), choisissez **Suivre le style du cadran** pour profiter du mode AMOLED AOD dédié à chaque cadran.

---

## インストール手順 (JP)

**Xiaomi Redmi Watch 6（`432 × 514 px`・HyperOS）専用**のカスタムウォッチフェイスパックです。

### 推奨方法 — Gadgetbridge（Android）

1. [Releases（`v1.1.0`）](https://github.com/christiancabrero/redmi-watch-6-watchfaces-pack/releases/latest) から `.zip` パックをダウンロードして解凍するか、[`build/`](build/) フォルダから好みの `.face` ファイルを個別にダウンロードします。
2. **Xiaomi Redmi Watch 6** とペアリング済みの Android スマホで **Gadgetbridge** を起動します。
3. ファイルマネージャーから `.face` ファイルをタップし **Gadgetbridge** で開く（または Gadgetbridge 内の時計メニュー → **インストール** から `.face` を選択）して転送を実行します。
4. 数秒待つとウォッチに反映されます。
5. すべてのファイルに固有 ID（`167220001`〜`167220006`）を割り当てているため、**6種類すべてを同時にインストール可能**です。

### 常時表示（AOD）設定

- ウォッチ本体の設定 → **常時表示ディスプレイ（AOD）** で「**ウォッチフェイスに合わせる**」を選択すると、各デザイン専用の AMOLED AOD が有効になります。

---

## 安装指南 (CN)

本合集专为 **Xiaomi Redmi Watch 6（`432 × 514 px`，HyperOS）** 定制编译。

### 推荐方式 — Gadgetbridge（Android）

1. 前往 [Releases（`v1.1.0`）](https://github.com/christiancabrero/redmi-watch-6-watchfaces-pack/releases/latest) 下载完整 `.zip` 表盘包并解压，或在 [`build/`](build/) 目录中单独下载任意 `.face` 文件。
2. 在已配对 **Xiaomi Redmi Watch 6** 的 Android 手机上打开 **Gadgetbridge**。
3. 在文件管理器中点击 `.face` 文件并选择使用 **Gadgetbridge** 打开（或在 Gadgetbridge 设备菜单中选择 **安装** 并选取 `.face` 文件）。
4. 确认传输并等待几秒钟即可自动同步至手表。
5. 全部 6 款表盘均采用独立 ID（`167220001`–`167220006`），**可同时安装共存**，互不覆盖。

### 息屏显示（AOD）提示

- 请在手表设置 → **息屏显示（AOD）** 中选择 **跟随表盘样式**，以启用每款表盘专属的纯黑 AMOLED AOD 模式。

---

## Build from Source

All 6 watch faces and GitHub showcase screenshots are generated reproducibly by [`compile_pack.py`](compile_pack.py):

- **Requirements:** Python 3.10+, `Pillow`, `resvg-py`, and Mono (`mono`) on macOS/Linux (or native .NET on Windows) together with the Xiaomi EasyFace `Compiler_v423.exe` toolchain placed in `./tools/` (not redistributed in this public repo).
- **Run full compilation:**

```bash
python3 compile_pack.py
```

The script automatically renders all vector/bitmap assets (Normal + AOD), writes UTF-16 `.fprj` XML definitions for `DeviceType="565"`, compiles all 6 `.face` binaries into `build/`, verifies their binary headers (`Faces=2`, `AOD=True`, unique IDs), and regenerates the preview boards in `screenshots/`.

---

## License & Disclaimer

- Non-commercial personal watch face project created for the **Xiaomi Redmi Watch 6**.
- All brand names, logos, and retro designs referenced (Casio, Apple, BIOS) belong to their respective owners and are used purely as fan-made tribute watch faces.
