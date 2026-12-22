<!-- docs/330_dev-environment-setup.md -->
# ISPC 開發環境建置、前置準備與檢查清單

> 路徑：`docs/330_dev-environment-setup.md`
> 適用情境：在第二台電腦或重灌環境接續開發 `ispc-monorepo`
> 關聯文件：`docs/321_tech-stack.md`、`docs/125_desktop-image-manager-architecture.md`

## 1. 事前準備（帳號、密碼、機密與專案常數）

在裝工具前，先從密碼管理器或既有機器備齊以下項目（**禁止明文存進 Git**）：

- **Git / GitHub**：GitHub 帳號、SSH Key 或 PAT（能讀寫 `ispc-monorepo` 與查看 Actions）。
- **Cloudflare 帳號與識別碼**：
  - 登入帳密／2FA（需能存取 `specic.date` 網域、Workers、D1、R2）。
  - Account ID：`8f10e62ead201567824231b4e7afe733`
  - D1 `ispc-db` ID：`2b3188f9-5890-4d42-af03-5cf34ad1dc42`
  - R2 Bucket：`ispc-images`
  - 子網域：`api.specic.date`、`img.specic.date`、`files.specic.date`（預留）
- **本機密鑰與測試帳密**：
  - `apps/api-server/.dev.vars`（本機維持 `BETTER_AUTH_URL=http://localhost:8787`；勿與正式環境共用 `BETTER_AUTH_SECRET`）。
  - 煙霧測試用管理員帳密（`TEST_ADMIN_EMAIL` / `TEST_ADMIN_PASSWORD` 或 `INITIAL_ADMIN_*`）。
  - 桌面端／API 聯測所需的 `keyring` 登入帳密。
- **正式環境機密備份（僅供對照，不放本機明文檔）**：
  - `BETTER_AUTH_SECRET`（正式獨立密鑰）
  - `CF_ZONE_ID`、`CF_PURGE_TOKEN`（`ispc-cdn-purge`）
  - GitHub Repository Secrets：`CLOUDFLARE_API_TOKEN`、`CLOUDFLARE_ACCOUNT_ID`

## 2. 手動安裝項目（非套件、不會隨專案自動更新）

這類項目需在作業系統層級安裝或授權，換機時最容易漏：

| 項目 | 說明 | 檢查指令 |
|---|---|---|
| **Git** | 版本控制與換機拉取倉庫 | `git --version` |
| **Node.js** | 建議 LTS / `22.x`（對齊 CI） | `node -v` |
| **Python** | 桌機殼層（`pywebview`）與 `packages/py_core` 影像處理 | `python --version` |
| **Microsoft Edge WebView2 Runtime** | Windows 內建多數已帶；若缺會導致 `pywebview` 無法開窗 | 確認系統已安裝 WebView2 Runtime |
| **編輯器與終端機** | VS Code / Windows Terminal / PowerShell | 確認可開啟專案目錄 |
| **防毒／EDR 例外設定** | 避免誤殺 `node.exe`、`workerd.exe` 或造成 CLI 閃退 | 確認專案與快取目錄未被隔離 |

> 視團隊習慣而定的 CLI：若需要本機操作 GitHub Actions/PR 可裝 `gh`；若本機 `wrangler` 仍遇環境閃退，可優先改用 GitHub Actions 部署 `api-server`、網頁 Console 查 D1/R2。

## 3. 可由指令安裝／更新的依賴（換機後執行）

底層執行環境就緒後，用套件管理指令還原：

```bash
# 1. 啟用 Corepack / pnpm（依專案 packageManager 規格）
corepack enable
pnpm --version

# 2. 安裝 JS/TS monorepo 依賴
pnpm install --frozen-lockfile

# 3. 安裝 Python 依賴（依實際 venv / uv / pip 慣例）
python -m pip install --upgrade pip
python -m pip install pywebview pillow keyring
```

##  4. 首次開機設定步驟

```
# Clone 倉庫：
git clone <repo-url> ispc-monorepo && cd ispc-monorepo
```

- 還原機密檔：建立 apps/api-server/.dev.vars（確認在 .gitignore 內）。

- 還原依賴：執行第 3 節的 pnpm install --frozen-lockfile 與 Python 套件安裝。

- CLI 登入（若本機需跑 Wrangler）：pnpm --filter @ispc/api-server exec wrangler login

## 5. 驗收檢查（確認可開始寫扣）

```
# 檢查工具版本
git --version && node -v && pnpm -v && python --version

# 檢查本機 auth 煙霧測試（需先備妥 .dev.vars 測試帳密）
pnpm --filter @ispc/api-server run test:auth

# 檢查線上 API 連通性
curl -sS [https://api.specic.date/health](https://api.specic.date/health)
```

預期 https://api.specic.date/health 回傳 {"ok":true,"service":"ispc-api-server"}。

預期 test:auth 通過（Health、註冊阻擋、登入、/api/v1/me 與 isActive 守衛）。


### 換機時最容易漏的兩個細節
* **`.dev.vars` 與正式 Secret 分離**：第二台電腦別直接把正式環境的 `BETTER_AUTH_SECRET` 或 `BETTER_AUTH_URL` 塞進 `.dev.vars`。
* **Python 環境隔離**：若公司有多個小工具，建議在 `docs/330_dev-environment-setup.md` 補上你偏好的虛擬環境路徑（例如 `.venv`），避免套件版本互打。

<ElicitationsGroup message="環境文件骨架完成後，下一步想怎麼走？">
  <Elicitation label="把這份文件寫入 repo 並補齊 Python venv 慣例" query="請幫我補充 docs/330_dev-environment-setup.md 中 Python 虛擬環境與 keyring 首次登入的驗收細節。"/>
  <Elicitation label="回到主線：實作桌面登入與 /api/v1/images 路由" query="開發環境文件先記下，請依照 docs/125_desktop-image-manager-architecture.md 開始實作 apps/api-server 的桌面 Bearer Token 登入與 /api/v1/images 路由。"/>
</ElicitationsGroup>






## 其他
請說明 keyring，請給我概念

keyring 是 python 的第三方套件，提供python介面，真正加密與保存憑證的是 Windows Credential Manager
本地程式驗證 token 得到後，不把認證的 token 寫進 .env 或 json檔，而是交給作業系統的憑證庫加密保存，需要時再請系統解鎖拿出來，存為檔案容易外洩，交由作token業系統，更安全。

keyring 只處理保管 token的，先完成身分驗證、拿到 api-server 發出的 Desktop Bearer Token，才呼叫 keyring 把它存進作業系統憑證庫。
