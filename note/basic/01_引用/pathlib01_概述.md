# Python 的 pathlib 核心是 Path 物件，用斜線 / 就能跨平台拼接路徑，也把常見的讀寫、查詢與遍歷包成方法。

1. 建立與拼接路徑

• Path.cwd() / Path.home()：取得目前工作目錄、使用者家目錄。
• Path(__file__).resolve().parent：常拿來定位腳本所在資料夾（比依賴執行時的 cwd 穩）。
• p / "sub" / "file.txt" 或 p.joinpath("sub", "file.txt")：拼接路徑。
• p.resolve()：轉成絕對路徑並解析符號連結。

2. 拆解與改名（純路徑操作，不碰硬碟）

• .parent / .parents：上一層目錄、所有祖先目錄。
• .name：完整檔名（含副檔名）。
• .stem：不含最後副檔名的主檔名。
• .suffix / .suffixes：副檔名（含點）、多層副檔名清單。
• .with_name("new.txt") / .with_suffix(".webp")：產生替換檔名或副檔名的新 Path。
• .relative_to(base)：算出相對於 base 的相對路徑。

3. 狀態檢查

• .exists()：路徑是否存在。
• .is_file() / .is_dir()：是否為檔案、是否為資料夾。
• .stat()：取得大小、修改時間等中繼資料（例如 .stat().st_size）。

4. 檔案讀寫與管理

• .read_text(encoding="utf-8") / .write_text("...", encoding="utf-8")：快速讀寫文字（write_text 會覆寫）。
• .read_bytes() / .write_bytes(data)：讀寫二進位資料。
• .open(mode="r", encoding="utf-8")：需要串流或附加模式時用。
• .touch()：建立空檔或更新修改時間。
• .rename(target) / .replace(target)：重新命名或搬移（replace 在目標存在時較常直接覆寫）。
• .unlink(missing_ok=True)：刪除檔案。

5. 目錄建立與遍歷

• .mkdir(parents=True, exist_ok=True)：建資料夾，順便補齊上層目錄且存在不報錯。
• .rmdir()：只刪空資料夾（非空需改用 shutil.rmtree）。
• .iterdir()：列出一層內的項目。
• .glob("*.py") / .rglob("*.py")：依萬用字元找檔案（rglob 會遞迴子資料夾）。
完整細節可對照 Python 3 pathlib 官方說明文件。
如果你想看更貼近實務的寫法，可以告訴我：
• 目標情境（例如批次轉檔、清暫存、找設定檔）
• 專案使用的 Python 版本
這樣我可以直接給你對應的片段與避坑點。
