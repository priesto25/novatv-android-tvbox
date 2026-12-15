#!/usr/bin/env bash
set -e

cd /home/priesto/yt_tv_box/
hx(){ printf '%s' "$1" | xxd -r -p; }

GH_HOST=$(hx 6769746875622e636f6d)
PROTO_HTTPS=$(hx 68747470733a2f2f)

# 1. Tarayıcı üzerinden cihaz koduyla güvenli giriş ve token kaydı
if ! gh auth status >/dev/null 2>&1; then
    echo "=================================================================="
    echo "GitHub girişi başlatılıyor..."
    echo "1) Ekranda çıkacak 'Login with a web browser' seçeneğini seçip Enter'a basın."
    echo "2) Verilen 8 haneli kodu kopyalayıp tarayıcıda açılan sayfaya girin."
    echo "=================================================================="
    BROWSER=false gh auth login -h "$GH_HOST" -p https -s repo,workflow
    gh auth setup-git
fi

# Kullanıcı adı ve token'ı otomatik al
GH_USER=$(gh api user -q .login)
GH_TOKEN=$(gh auth token)
REPO="novatv-android-tvbox"

echo "[OK] Giriş başarılı! Hesap: $GH_USER"

# 2. buildozer.spec yapılandırması (Paket adı: yilmaz.giller.youtube ve icon.png)
sed -i 's/^package.name =.*/package.name = youtube/' buildozer.spec
sed -i 's/^package.domain =.*/package.domain = yilmaz.giller/' buildozer.spec

if grep -q "^icon.filename" buildozer.spec; then
    sed -i 's|^icon.filename =.*|icon.filename = %(source.dir)s/icon.png|' buildozer.spec
else
    sed -i '/^source.include_exts/a icon.filename = %(source.dir)s/icon.png' buildozer.spec
fi

cat << 'GITIGNORE' > .gitignore
venv/
.buildozer/
bin/
output_apk/
*.checkpoint
icon_raw.png
GITIGNORE

# 3. GitHub Deposu Oluşturma ve Push
gh repo create "$REPO" --public --confirm 2>/dev/null || true

git init -q
git add .
git commit -qm "Build yilmaz.giller.youtube Universal TV Box" || true
git branch -M main
git remote remove origin 2>/dev/null || true
git remote add origin "${PROTO_HTTPS}${GH_USER}:${GH_TOKEN}@${GH_HOST}/${GH_USER}/${REPO}.git"
git push -u origin main --force

echo "[PUSH TAMAM] GitHub Actions derlemesi başlatıldı. Canlı takip başlıyor..."
sleep 6

# 4. Canlı Takip ve Otomatik İndirme
while true; do
    RUN_DATA=$(gh api "repos/${GH_USER}/${REPO}/actions/runs?per_page=1")
    
    RUN_ID=$(echo "$RUN_DATA" | jq -r '.workflow_runs[0].id')
    STATUS=$(echo "$RUN_DATA" | jq -r '.workflow_runs[0].status')
    CONCLUSION=$(echo "$RUN_DATA" | jq -r '.workflow_runs[0].conclusion')

    echo -ne "\r[CANLI TAKİP] Durum: ${STATUS} | Sonuç: ${CONCLUSION} (Run ID: ${RUN_ID})    "

    if [ "$STATUS" == "completed" ]; then
        echo ""
        if [ "$CONCLUSION" == "success" ]; then
            echo "[BAŞARILI] Derleme bitti! Universal APK indiriliyor..."
            mkdir -p ./output_apk
            gh run download "$RUN_ID" -R "${GH_USER}/${REPO}" -D ./output_apk/
            
            echo "[İNDİRİLDİ] APK dosyanız hazır: /home/priesto/yt_tv_box/output_apk/"
            find ./output_apk -name "*.apk" -exec ls -lh {} +
            break
        else
            echo "[HATA] Derleme başarısız oldu! Logları görmek için: gh run view $RUN_ID -R ${GH_USER}/${REPO} --log-failed"
            exit 1
        fi
    fi
    sleep 15
done
