# Password protection (HTTP Basic Auth)

The tools site can be gated with **HTTP Basic Authentication**: the browser shows a username/password dialog before serving pages. On Apache (typical cPanel hosting), failed logins show a **401 Unauthorized** page (often Apache’s default “could not verify that you are authorized…” text).

---

## Option A: cPanel “Directory Privacy” (recommended on shared hosting)

1. In **cPanel**, open **Directory Privacy** (or **Password Protect Directories**).
2. Select the folder to protect (e.g. **`public_html`** for the whole site, or a subfolder like **`public_html/tools`**).
3. Turn protection **on** and **create at least one user** (username + password). Save.

**Important:** Log in with the **username and password you created in cPanel**. Those credentials are stored in a **`.htpasswd`** file whose path is written into **`.htaccess`** by cPanel—usually **not** the same as the `ETD` / `e2e` line in this repo’s `frontend/.htpasswd` unless you manually point `AuthUserFile` there.

### If the login box appears but the password is always rejected

- **Reset or add a user** in Directory Privacy for that same folder (change password or create a new user).
- Try a **private/incognito** window (browsers cache failed Basic Auth).
- In **File Manager**, open **`public_html/.htaccess`** and confirm there is a single, consistent **`AuthUserFile`** path; that file must exist on the server.
- Avoid **duplicate** Basic Auth rules (e.g. cPanel’s block **plus** a second manual `AuthType Basic` from another snippet)—they can break which file is checked.

---

## Option B: Manual Apache (`.htaccess` + `.htpasswd`)

Use this if you are **not** using cPanel Directory Privacy for that folder, or you manage Apache yourself.

Files in this repo:

| File | Purpose |
|------|--------|
| `apache-tools.htaccess` | Copy to the server, rename to **`.htaccess`**, set **`AuthUserFile`** to the **full server path** to `.htpasswd`. |
| `.htpasswd` | Example user **`ETD`**, password **`e2e`** (Apache `apr1` hash). |

To change the password on the server:

```bash
htpasswd -bm .htpasswd ETD 'your-new-password'
```

The sample `apache-tools.htaccess` only protects **`index.html`**, **`xcoderesults.html`**, and **`mp3-strip.html`**. Adjust the `FilesMatch` pattern if your layout differs.

---

## Tools landing page

`tools-index.html` is a minimal index with links to XCResult and MP3 tools. On the server you can deploy it as **`index.html`** if that vhost is only the tools menu.

---

## Caddy

If you terminate TLS with **Caddy** instead of Apache, see **`caddy-tools-basicauth.caddy`** (same idea; default 401 wording may differ from Apache).

---

## Security notes

- Use **HTTPS** only for Basic Auth (password is sent on every request; without TLS it is visible on the network).
- Credentials embedded in **JavaScript** (e.g. for API download headers) are **not secret**—anyone can read page source. Real protection for static HTML is **server-side** auth like Directory Privacy or `.htaccess`.

---

## Unified API server (Mac backend)

The **unified-server** Flask app can enforce separate **HTTP Basic Auth** on HTML responses (defaults **`ETD` / `e2e`**, overridable with env vars and CLI flags). See **`unified-server/app.py`** (`--html-basic-user`, `--html-basic-password`, `--no-html-basic`). That is independent of cPanel static hosting.
