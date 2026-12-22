import os
import time
import requests
from DrissionPage import ChromiumPage, ChromiumOptions

# --- MAPPING MANUEL DES FICHIERS PAR ID ---
UID_TO_APKS = {
    "2306000100": ["run1.apk",],
    "2306000101": ["run2.apk",],
    "2306000102": ["run3.apk",],
    "2306000103": ["run4.apk",],
    "2306000104": ["run5.apk",],
    "2306000105": ["run6.apk",],
    "2306000106": ["run7.apk",],
    "2306000107": ["run8.apk",],
    "2306000108": ["run9.apk",],
    "2306000109": ["run10.apk",],
    # Ajoute ici d'autres IDs et leurs listes de fichiers :
    # "2306000203": ["emul1c.apk", "emul2c.apk", "emul3c.apk", "emul4c.apk"],
}


def upload_single_apk(uid, apk_path, cookies, ua):
    if not os.path.exists(apk_path):
        print(f"❌ [ID {uid}] Fichier introuvable : {apk_path}")
        return

    filename = os.path.basename(apk_path)
    print(f"[{uid}] Envoi de {apk_path}...")

    url = "https://www.uptoplay.net/filemanager.php"
    params = {"service": "apkonserver01", "username": uid}
    data = {"api": "upload", "dir": ""}
    headers = {"User-Agent": ua}

    with open(apk_path, "rb") as f:
        files = {
            "file": (
                filename,
                f,
                "application/vnd.android.package-archive",
            )
        }
        response = requests.post(
            url,
            params=params,
            cookies=cookies,
            data=data,
            files=files,
            headers=headers,
        )

    if response.status_code == 200:
        if "filemanager.php" in response.text or filename in response.text:
            print(f"✅ [ID {uid}] Envoi de {filename} RÉUSSI !")
        else:
            print(f"⚠️ [ID {uid}] Réponse inattendue pour {filename} (Cloudflare a peut-être bloqué le POST).")
    else:
        print(f"❌ [ID {uid}] Erreur serveur ({response.status_code}) pour {filename}")


def process_uid(uid, apk_list):
    print(f"\n--- [ID {uid}] Démarrage ({len(apk_list)} fichier(s) prévu(s)) ---")

    co = ChromiumOptions()
    co.set_argument("--headless")
    co.set_argument("--no-sandbox")
    co.set_argument("--disable-gpu")

    page = None
    try:
        page = ChromiumPage(co)
        page.get(f"https://www.uptoplay.net/filemanager.php?username={uid}")
        time.sleep(10)

        cookies = {c["name"]: c["value"] for c in page.cookies()}
        ua = page.user_agent
        page.quit()
        page = None

        for apk_path in apk_list:
            upload_single_apk(uid, apk_path, cookies, ua)
            time.sleep(2)

    except Exception as e:
        print(f"❌ [ID {uid}] Erreur critique : {e}")
        if page is not None:
            page.quit()


# Lancement
for uid, apk_list in UID_TO_APKS.items():
    process_uid(uid, apk_list)
    time.sleep(5)