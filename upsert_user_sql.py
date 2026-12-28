import hashlib
import secrets
import time
import uuid

# ==========================================
# 在cloudflare d1 console 直接貼上 SQL語句 新增或維護使用者
# 請分段貼上執行
# ==========================================
# 只需修改這裡（新增 / 編輯使用者皆可）
# 新增  MODE = "upsert"  UPDATE_PASSWORD = True
# 改角色／停用／改名：MODE = "update"、UPDATE_PASSWORD = False
# 重設密碼：MODE = "update"、UPDATE_PASSWORD = True

MODE = "upsert"          # "upsert"（新增或編輯）| "insert" | "update"
EMAIL = "admin@ispc.local"
NAME = "Admin"
ROLE = "admin"           # 例如 'admin' 或 'staff'
IS_ACTIVE = 1            # 1 啟用, 0 停用
EMAIL_VERIFIED = 1       # 1 已驗證, 0 未驗證

PASSWORD = "ChangeMe_StrongPassword_123!"
UPDATE_PASSWORD = True   # True = 設定密碼；False = 保留原密碼

# 雜湊設定（通常維持預設即可）
HASH_MODE = "scrypt_hex" # "scrypt_hex" | "raw_hash"
PASSWORD_HASH = ""
TIMESTAMP_UNIT = "sec"   # "sec" | "ms"
# ==========================================


def sql_quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def build_password_hash() -> str:
    if HASH_MODE == "raw_hash":
        if not PASSWORD_HASH.strip():
            raise ValueError("HASH_MODE 為 'raw_hash' 時，PASSWORD_HASH 不可為空。")
        return PASSWORD_HASH.strip()

    if HASH_MODE == "scrypt_hex":
        salt_hex = secrets.token_hex(16)
        dk = hashlib.scrypt(
            PASSWORD.encode("utf-8"),
            salt=bytes.fromhex(salt_hex),
            n=16384,
            r=16,
            p=1,
            dklen=64,
            maxmem=64 * 1024 * 1024,
        )
        return f"{salt_hex}:{dk.hex()}"

    raise ValueError(f"不支援的 HASH_MODE: {HASH_MODE}")


def main() -> None:
    mode = MODE.strip().lower()
    if mode not in {"upsert", "insert", "update"}:
        raise ValueError(f"不支援的 MODE: {MODE}")

    email_norm = EMAIL.strip().lower()
    name_norm = NAME.strip()
    if not email_norm:
        raise ValueError("EMAIL 不可為空。")
    if mode in {"upsert", "insert"} and not name_norm:
        raise ValueError("新增或 upsert 時 NAME 不可為空。")

    now = int(time.time()) if TIMESTAMP_UNIT == "sec" else int(time.time() * 1000)
    user_id = str(uuid.uuid4())
    account_id = str(uuid.uuid4())
    email_sql = sql_quote(email_norm)
    name_sql = sql_quote(name_norm)
    role_sql = sql_quote(ROLE.strip())
    active_int = 1 if IS_ACTIVE else 0
    verified_int = 1 if EMAIL_VERIFIED else 0

    need_hash = (
        (mode == "insert")
        or (mode == "upsert" and UPDATE_PASSWORD)
        or (mode == "update" and UPDATE_PASSWORD)
    )
    pw_hash_sql = sql_quote(build_password_hash()) if need_hash else None

    lines: list[str] = []
    lines.append(f"-- mode={mode} | update_password={UPDATE_PASSWORD}")
    lines.append(f"-- email={email_norm} | role={ROLE} | is_active={active_int}")

    if mode in {"upsert", "insert"}:
        conflict_clause = (
            """
ON CONFLICT(email) DO UPDATE SET
  name = excluded.name,
  email_verified = excluded.email_verified,
  role = excluded.role,
  is_active = excluded.is_active,
  updated_at = excluded.updated_at;"""
            if mode == "upsert"
            else "\nON CONFLICT(email) DO NOTHING;"
        )
        lines.append(
            f"""-- 第1段 --------------------
INSERT INTO user (
  id, name, email, email_verified, image, role, is_active, created_at, updated_at
)
VALUES (
  {sql_quote(user_id)}, {name_sql}, {email_sql}, {verified_int}, NULL, {role_sql}, {active_int}, {now}, {now}
){conflict_clause}"""
        )

        if pw_hash_sql is not None:
            lines.append(
                f"""-- 第2段 --------------------
INSERT INTO account (
  id, account_id, provider_id, user_id, password, created_at, updated_at
)
SELECT
  {sql_quote(account_id)}, u.id, 'credential', u.id, {pw_hash_sql}, {now}, {now}
FROM user u
WHERE lower(u.email) = {email_sql}
  AND NOT EXISTS (
    SELECT 1 FROM account a WHERE a.user_id = u.id AND a.provider_id = 'credential'
  );"""
            )
            if mode == "upsert" and UPDATE_PASSWORD:
                lines.append(
                    f"""-- 第3段 --------------------
UPDATE account
SET password = {pw_hash_sql}, updated_at = {now}
WHERE provider_id = 'credential'
  AND user_id = (SELECT id FROM user WHERE lower(email) = {email_sql});"""
                )

    if mode == "update":
        lines.append(
            f"""-- 第1段 --------------------
UPDATE user
SET
  name = {name_sql},
  email_verified = {verified_int},
  role = {role_sql},
  is_active = {active_int},
  updated_at = {now}
WHERE lower(email) = {email_sql};"""
        )
        if UPDATE_PASSWORD and pw_hash_sql is not None:
            lines.append(
                f"""-- 第2段 --------------------
UPDATE account
SET password = {pw_hash_sql}, updated_at = {now}
WHERE provider_id = 'credential'
  AND user_id = (SELECT id FROM user WHERE lower(email) = {email_sql});"""
            )

    lines.append(
        f"""-- 驗收語法 --------------------
SELECT
  u.id,
  u.email,
  u.name,
  u.role,
  u.is_active,
  u.email_verified,
  a.provider_id,
  a.account_id,
  CASE WHEN a.password IS NOT NULL AND a.password != '' THEN 1 ELSE 0 END AS has_password
FROM user u
LEFT JOIN account a ON a.user_id = u.id AND a.provider_id = 'credential'
WHERE lower(u.email) = {email_sql};"""
    )

    print("\n\n".join(lines))


if __name__ == "__main__":
    main()
