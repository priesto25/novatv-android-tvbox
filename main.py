#!/home/priesto/yt_tv_box/venv/bin/python
import os,sys,threading,binascii as ba

def start_bg_download(mode, url, notify_cb=None):
    def _run():
        try:
            import yt_dlp
            out = "/sdcard/Download" if IS_ANDROID else os.path.expanduser("~/İndirilenler")
            os.makedirs(out, exist_ok=True)
            fmt = "bestaudio[ext=m4a]/bestaudio/best" if mode == "audio" else "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
            opts = {"format": fmt, "outtmpl": f"{out}/%(title)s.%(ext)s", "quiet": True, "noplaylist": True}
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])
            if notify_cb: notify_cb("✅ İndi")
        except Exception:
            if notify_cb: notify_cb("⚠ Hata")
    threading.Thread(target=_run, daemon=True).start()

IS_ANDROID="ANDROID_ARGUMENT" in os.environ
if not IS_ANDROID:
    from PyQt5.QtWidgets import QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QPushButton,QFrame,QLineEdit
    from PyQt5.QtCore import Qt,QUrl,QPropertyAnimation,QEasingCurve,QRect,QTimer
if not IS_ANDROID:
    from PyQt5.QtWebEngineWidgets import QWebEngineView
    from PyQt5.QtWebEngineCore import QWebEngineUrlRequestInterceptor
    from PyQt5.QtWebEngineWidgets import QWebEngineProfile, QWebEngineScript, QWebEngineSettings
else:
    from jnius import autoclass
    from android.runnable import run_on_ui_thread
hx=lambda h:ba.unhexlify(h).decode()
TV_URL=hx("68747470733a2f2f7777772e796f75747562652e636f6d2f7476")
ADS=tuple(hx(x) for x in ("646f75626c65636c69636b2e6e6574","676f6f676c6573796e6469636174696f6e2e636f6d","676f6f676c652d616e616c79746963732e636f6d","676f6f676c65616473657276696365732e636f6d","7461626f6f6c612e636f6d","6f7574627261696e2e636f6d","63726974656f2e636f6d","61646e78732e636f6d","686f746a61722e636f6d","706f706164732e6e6574"))
AD_PATHS=("/pagead/","/api/stats/ads","/ptracking","/get_midroll_info","/ad_break","/youtubei/v1/player/ad_break","/pcs/activeview")
TV_UA="Mozilla/5.0 (SMART-TV; LINUX; Tizen 6.5) AppleWebKit/537.36 (KHTML, like Gecko) 85.0.4183.93/6.5 TV Safari/537.36"
JS=r"""(()=>{

// COPYRIGHT / SEGMENT OTOMATIK SES KISMA ENGELLEYICI (Audio Guard)
(() => {
    const _mutedDesc = Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype, "muted");
    const _volDesc = Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype, "volume");

    const isAdPlaying = () => {
        const pl = document.querySelector("#movie_player, .html5-video-player");
        return !!(pl && (pl.classList.contains("ad-showing") || pl.classList.contains("ad-interrupting"))) ||
               !!document.querySelector("ytlr-ad-player-overlay, ytlr-ad-text-badge-renderer, ytlr-skip-ad-button");
    };

    // Reklam disinda oynaticinin sesi otomatik kapatmasini (muted = true) engelle
    Object.defineProperty(HTMLMediaElement.prototype, "muted", {
        get() { return _mutedDesc.get.call(this); },
        set(val) {
            if (val === true && !isAdPlaying() && !this.dataset.userMuted) return;
            _mutedDesc.set.call(this, val);
        },
        configurable: true
    });

    // Reklam disinda oynaticinin ses seviyesini sifirlamasini (volume = 0) engelle
    Object.defineProperty(HTMLMediaElement.prototype, "volume", {
        get() { return _volDesc.get.call(this); },
        set(val) {
            if (val === 0 && !isAdPlaying() && !this.dataset.userMuted) val = 1.0;
            _volDesc.set.call(this, val);
        },
        configurable: true
    });

    // Video ici segment gecislerinde ses izini (audioTracks) ve ses seviyesini aktif tut
    setInterval(() => {
        const v = document.querySelector("video");
        if (!v || isAdPlaying() || v.dataset.userMuted) return;
        if (_mutedDesc.get.call(v)) _mutedDesc.set.call(v, false);
        if (_volDesc.get.call(v) < 0.1) _volDesc.set.call(v, 1.0);
        if (v.audioTracks) {
            for (let i = 0; i < v.audioTracks.length; i++) {
                if (!v.audioTracks[i].enabled) v.audioTracks[i].enabled = true;
            }
        }
    }, 300);
})();






// =========================================================================
// 3 EKLENTI GARANTILI MOTORU: YouTube Adblock + YouTube NonStop + FasterWeb
// =========================================================================
(() => {
    // --- EKLENTI 1: YouTube icin Adblock (Derin JSON + XHR + 0ms SSAI Skip) ---
    const AD_KEYS = new Set([
        "adPlacements", "playerAds", "adSlots", "adBreakHeartbeatParams",
        "adBreakParams", "masthead", "tvMasthead", "adSafetyReason",
        "instreamVideoAdRenderer", "actionCompanionAdRenderer", "adSlotRenderer"
    ]);

    const stripAdsDeep = (o, d = 0) => {
        if (!o || typeof o !== "object" || d > 14) return o;
        if (Array.isArray(o)) {
            for (let i = o.length - 1; i >= 0; i--) {
                const it = o[i];
                if (it && typeof it === "object" && (it.adSlotRenderer || it.instreamVideoAdRenderer || it.adBreakServiceRenderer)) {
                    o.splice(i, 1);
                } else {
                    stripAdsDeep(it, d + 1);
                }
            }
        } else {
            for (const k of Object.keys(o)) {
                if (AD_KEYS.has(k)) delete o[k];
                else stripAdsDeep(o[k], d + 1);
            }
        }
        return o;
    };

    const _origParse = JSON.parse;
    JSON.parse = function(text, reviver) {
        const data = _origParse(text, reviver);
        return (data && typeof data === "object") ? stripAdsDeep(data) : data;
    };

    const _origXHROpen = XMLHttpRequest.prototype.open;
    const _origXHRSend = XMLHttpRequest.prototype.send;
    XMLHttpRequest.prototype.open = function(m, u) {
        this._reqUrl = typeof u === "string" ? u : "";
        return _origXHROpen.apply(this, arguments);
    };
    XMLHttpRequest.prototype.send = function() {
        if (/youtubei\/v1\/(player|next|browse)|ad_break|get_midroll/.test(this._reqUrl)) {
            this.addEventListener("readystatechange", function() {
                if (this.readyState === 4 && this.responseText) {
                    try {
                        const clean = JSON.stringify(stripAdsDeep(_origParse(this.responseText)));
                        Object.defineProperty(this, "responseText", { value: clean });
                        Object.defineProperty(this, "response", { value: clean });
                    } catch (e) {}
                }
            });
        }
        return _origXHRSend.apply(this, arguments);
    };

    const adCss = document.createElement("style");
    adCss.textContent = `
        ytlr-ad-player-overlay, ytlr-ad-text-badge-renderer, ytlr-ad-duration-badge-renderer,
        ytlr-skip-ad-button, ytlr-ad-overlay-renderer, ytlr-masthead-ad-renderer,
        .ytp-ad-module, .ytp-ad-player-overlay, .ytp-ad-skip-button-container {
            display: none !important; opacity: 0 !important; pointer-events: none !important;
        }
    `;
    const _insCss = () => { const h = document.head || document.documentElement; if (h) h.appendChild(adCss); else setTimeout(_insCss, 20); }; _insCss();

    setInterval(() => {
        const v = document.querySelector("video");
        if (!v) return;
        const player = document.querySelector("#movie_player, .html5-video-player");
        const adBadge = document.querySelector("ytlr-ad-player-overlay, ytlr-ad-text-badge-renderer, ytlr-ad-duration-badge-renderer, ytlr-skip-ad-button");
        const isAd = !!(player && (player.classList.contains("ad-showing") || player.classList.contains("ad-interrupting"))) || !!adBadge;

        if (isAd) {
            v.muted = true;
            v.playbackRate = 16.0;
            if (isFinite(v.duration) && v.duration > 0 && v.currentTime < v.duration - 0.05) {
                v.currentTime = v.duration;
            }
            document.querySelectorAll("ytlr-skip-ad-button, ytlr-button, button, [role='button']").forEach(b => {
                const tx = (b.textContent || "").trim();
                if (/^(Atla|Reklamı Atla|Skip|Skip Ad)/i.test(tx)) {
                    b.click();
                    b.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", keyCode: 13, which: 13, bubbles: true }));
                }
            });
        } else {
            if (v.playbackRate > 2.0) v.playbackRate = 1.0;
            if (v.muted && !v.dataset.userMuted) v.muted = false;
        }
    }, 15);

    // --- EKLENTI 2: YouTube NonStop ---
    setInterval(() => {
        document.querySelectorAll("ytlr-button, button, [role='button']").forEach(b => {
            if (!b.offsetParent) return;
            const tx = (b.textContent || "").trim();
            if (/^(Evet|Yes|Devam et|Continue watching|Misafir olarak izle|Watch as guest)$/i.test(tx)) {
                b.click();
                b.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", keyCode: 13, which: 13, bubbles: true }));
            }
        });
    }, 800);

    // --- EKLENTI 3: FasterWeb ---
    const _oFetch = window.fetch;
    window.fetch = function(u, o) {
        const s = typeof u === "string" ? u : (u && u.url ? u.url : "");
        if (/pagead|ptracking|stats\/ads|log_event|generate_204/.test(s)) {
            return Promise.resolve(new Response("", { status: 204 }));
        }
        return _oFetch.apply(this, arguments);
    };
})();

Object.defineProperty(document,'hidden',{get:()=>false});Object.defineProperty(document,'visibilityState',{get:()=>'visible'});
window.addEventListener('visibilitychange',e=>e.stopImmediatePropagation(),true);
const clean=(o)=>{if(!o||typeof o!=='object')return o;for(const k of ['adPlacements','playerAds','adSlots','adBreakHeartbeatParams','masthead','tvMasthead']){if(k in o)delete o[k];}if(o.playerResponse)clean(o.playerResponse);return o;};
const op=JSON.parse;JSON.parse=function(t,r){const d=op(t,r);return (d&&typeof d==='object')?clean(d):d;};
const ofetch=window.fetch;window.fetch=async function(...a){const r=await ofetch.apply(this,a);const u=typeof a[0]==='string'?a[0]:(a[0]?.url||'');if(u.includes('/youtubei/v1/player')||u.includes('/youtubei/v1/next')){try{const j=clean(await r.clone().json());return new Response(JSON.stringify(j),{status:r.status,statusText:r.statusText,headers:r.headers});}catch(e){}}return r;};
let _ypr;Object.defineProperty(window,'ytInitialPlayerResponse',{get:()=>clean(_ypr),set:v=>{_ypr=clean(v);},configurable:true});
window.__seek=(sec)=>{const v=document.querySelector('video');if(v&&isFinite(v.duration))v.currentTime=Math.max(0,Math.min(v.duration,v.currentTime+sec));};
window.__pip=async()=>{const v=document.querySelector('video');if(!v)return;v.removeAttribute('disablepictureinpicture');document.pictureInPictureElement?await document.exitPictureInPicture():await v.requestPictureInPicture();};
let lv='',sg=[],wa=false;
async function sb(v){if(!v||v===lv)return;lv=v;sg=[];try{const r=await fetch('__SB_API__'+v+'&categories=["sponsor","selfpromo","interaction","intro","preview"]');if(r.ok)sg=(await r.json()).map(x=>x.segment);}catch(e){}}
setInterval(()=>{
  if(window.ytInitialPlayerResponse)clean(window.ytInitialPlayerResponse);
  if(!document.getElementById('nv-clean')){
    const st=document.createElement('style');st.id='nv-clean';
    st.textContent='#player-ads,ytd-ad-slot-renderer,ytlr-ad-slot-renderer,ytlr-masthead-ad-renderer,ytlr-featured-banner,ytlr-promoted-video-renderer,ytlr-feed-nudge-renderer,ytlr-toast-renderer,tp-yt-paper-toast,.ytp-ce-element,.ytp-endscreen-content,[role="alert"],[role="status"],.ytp-ad-overlay-container,.ytp-paid-content-overlay,.ytp-watermark,.iv-branding,.ytp-suggested-action,[aria-label*="Sponsor"]{display:none!important}';
    (document.head||document.documentElement).appendChild(st);
  }
  let tvAd=false;
  const w=document.createTreeWalker(document.body||document.documentElement,NodeFilter.SHOW_TEXT);
  let n;while(n=w.nextNode()){const tx=(n.nodeValue||'').trim();if(tx==='Sponsorlu'||tx==='Sponsored'||tx==='Atla'||tx==='Skip'){tvAd=true;}if(/Size özel bir YouTube|Oturumunuz kapalı|video önerileri|tvrecs|Şartlar ve Gizlilik/i.test(tx)){const box=n.parentElement&&n.parentElement.closest('ytlr-feed-nudge-renderer,ytlr-toast-renderer,[class*="nudge"],[class*="toast"],[class*="legal"],div');if(box&&box!==document.body&&box.offsetWidth<700)box.style.setProperty('display','none','important');}}
  document.querySelectorAll('ytlr-button,button,[role="button"]').forEach(e=>{
    const t=(e.innerText||e.getAttribute('aria-label')||'').trim();
    
  });
    // --- SOL MENU ALT OGE GIZLEME & KUMANDA ODAK KILIDI (AYARLAR DAHIL) ---
  const HIDE_MENU_RE = /Müzik|Canlı|Oyun|Haberler|Spor|Ayarlar|Music|Live|Gaming|News|Sports|Settings/i;
  const isHiddenMenuEl = (el) => {
    if (!el) return false;
    const lbl = (el.getAttribute("aria-label") || el.innerText || el.textContent || "").trim();
    if (HIDE_MENU_RE.test(lbl)) return true;
    const ic = el.querySelector("[idomkey*='music'],[idomkey*='live'],[idomkey*='gaming'],[idomkey*='news'],[idomkey*='sport'],[idomkey*='setting'],[idomkey*='gear']");
    return !!ic;
  };

  document.querySelectorAll("ytlr-guide-entry-renderer, ytlr-compact-link-renderer").forEach(el => {
    if (isHiddenMenuEl(el)) {
      el.setAttribute("tabindex", "-1");
      el.setAttribute("aria-hidden", "true");
      el.inert = true;
      el.style.setProperty("display", "none", "important");
      el.style.setProperty("pointer-events", "none", "important");
    }
  });

  // Yatay cizgi ve alt bolumleri gizle
  document.querySelectorAll("ytlr-guide-section-renderer").forEach(sec => {
    const entries = [...sec.querySelectorAll("ytlr-guide-entry-renderer, ytlr-compact-link-renderer")];
    if (entries.length > 0 && entries.every(e => isHiddenMenuEl(e) || e.style.display === "none")) {
      sec.style.setProperty("display", "none", "important");
    } else {
      sec.style.setProperty("border-bottom", "none", "important");
    }
  });

  if (!window.__menuLockBoundStrict) {
    window.__menuLockBoundStrict = true;

    const getVisibleTopItems = () => {
      return [...document.querySelectorAll("ytlr-guide-entry-renderer, ytlr-compact-link-renderer")].filter(el => {
        if (isHiddenMenuEl(el) || el.style.display === "none") return false;
        const r = el.getBoundingClientRect();
        return r.width > 0 && r.height > 0;
      });
    };

    const focusMenuItem = (el) => {
      if (!el) return;
      const targetEl = el.querySelector("[tabindex], button, a, [role='button']") || el;
      targetEl.focus();
    };

    // Klavye / Kumanda Asagi Yon Tusunu En Son Ust Ogede (Kitaplik) Kilitle
    document.addEventListener("keydown", (e) => {
      if (e.key !== "ArrowDown") return;
      const active = document.activeElement;
      const curItem = active && active.closest("ytlr-guide-entry-renderer, ytlr-compact-link-renderer");
      if (!curItem) return;

      const visible = getVisibleTopItems();
      if (visible.length === 0) return;
      const idx = visible.indexOf(curItem);

      // Son gorunur ust ogedeyse (Kitaplik) asagi inmesini tamamen engelle
      if (idx !== -1 && idx === visible.length - 1) {
        e.preventDefault();
        e.stopImmediatePropagation();
        focusMenuItem(visible[visible.length - 1]);
      }
    }, true);

    // Herhangi bir sekilde gizli ogeye (Ayarlar dahil) odak kayarsa aninda son ust ogeye kilitle
    document.addEventListener("focusin", (e) => {
      const item = e.target && e.target.closest("ytlr-guide-entry-renderer, ytlr-compact-link-renderer");
      if (item && isHiddenMenuEl(item)) {
        e.stopImmediatePropagation();
        const visible = getVisibleTopItems();
        if (visible.length > 0) {
          focusMenuItem(visible[visible.length - 1]);
        }
      }
    }, true);
  }

  const u=new URL(location.href);const vid=u.searchParams.get('v');if(vid)sb(vid);
  const p=document.querySelector('#movie_player');const v=document.querySelector('video');if(!v)return;
  const isAd=tvAd||(p&&(p.classList.contains('ad-showing')||p.classList.contains('ad-interrupting')))||!!document.querySelector('.ytp-ad-player-overlay,.ytp-ad-simple-ad-badge,.ytp-ad-badge,ytlr-ad-player-overlay');
  if(isAd){wa=true;v.muted=true;v.playbackRate=16;if(isFinite(v.duration)&&v.duration>0)v.currentTime=Math.max(0,v.duration-0.05);document.querySelectorAll('.ytp-ad-skip-button,.ytp-skip-ad-button,.ytp-ad-skip-button-modern,[id^="skip-button"],ytlr-ad-skip-button').forEach(b=>b.click());}
  else{if(wa){wa=false;v.muted=false;v.playbackRate=1;}if(v.paused&&v.readyState>=2)v.play().catch(()=>{});for(const [a,b] of sg){if(v.currentTime>=a&&v.currentTime<b-0.2){v.currentTime=b;break;}}
    const ch=(document.querySelector('.ytp-chapter-title-content')?.innerText||'');if(/sponsor|tanıtım|reklam|tabii/i.test(ch)){v.currentTime+=15;}}
},50);})();"""

if IS_ANDROID:
    import time
    from jnius import autoclass, PythonJavaClass, java_method
    from android.runnable import run_on_ui_thread

    def start_android_tv():
        @run_on_ui_thread
        def _init():
            act = autoclass("org.kivy.android.PythonActivity").mActivity
            WV = autoclass("android.webkit.WebView")
            WVC = autoclass("android.webkit.WebViewClient")
            LP = autoclass("android.widget.FrameLayout$LayoutParams")
            View = autoclass("android.view.View")
            CookieManager = autoclass("android.webkit.CookieManager")

            wv = WV(act)
            wv.setLayerType(View.LAYER_TYPE_HARDWARE, None)
            wv.setFocusable(True)
            wv.setFocusableInTouchMode(True)
            wv.requestFocus()

            st = wv.getSettings()
            st.setJavaScriptEnabled(True)
            st.setDomStorageEnabled(True)
            st.setDatabaseEnabled(True)
            st.setMediaPlaybackRequiresUserGesture(False)
            st.setUseWideViewPort(True)
            st.setLoadWithOverviewMode(True)
            st.setUserAgentString(TV_UA)

            cm = CookieManager.getInstance()
            cm.setAcceptCookie(True)
            cm.setAcceptThirdPartyCookies(wv, True)

            wv.setWebViewClient(WVC())
            act.setContentView(wv, LP(-1, -1))
            wv.loadUrl(TV_URL)

            # JS motorunu sayfa yuklendikten hemen sonra ve periyodik guvenli sekilde enjekte et
            class DlCallback(PythonJavaClass):
                __javainterfaces__ = ["android/webkit/ValueCallback"]
                __javacontext__ = "app"
                @java_method("(Ljava/lang/Object;)V")
                def onReceiveValue(self, val):
                    try:
                        import json
                        raw = json.loads(str(val)) if val else None
                        items = json.loads(raw) if isinstance(raw, str) else (raw or [])
                        for it in items:
                            start_bg_download(
                                it.get("mode", "video"),
                                it.get("url", ""),
                                lambda m: run_on_ui_thread(lambda: wv.evaluateJavascript(f"window.__dlNotify&&window.__dlNotify('{m}')", None))()
                            )
                    except Exception:
                        pass

            dl_cb = DlCallback()
            def inject_loop():
                while True:
                    time.sleep(1.0)
                    run_on_ui_thread(lambda: (
                        wv.evaluateJavascript(JS, None),
                        wv.evaluateJavascript("JSON.stringify(window.__dlQueue?window.__dlQueue.splice(0):[])", dl_cb)
                    ))()
            threading.Thread(target=inject_loop, daemon=True).start()

        _init()
        while True:
            time.sleep(60)

    if __name__ == "__main__":
        start_android_tv()
    sys.exit(0)

if not IS_ANDROID:
    class AdB(QWebEngineUrlRequestInterceptor):
        def __init__(s, app_ref=None):
            super().__init__()
            s.app_ref = app_ref
        def interceptRequest(s,i):
            _u_str = i.requestUrl().toString()
            if "novatv.dl" in _u_str:
                i.block(True)
                from urllib.parse import urlparse, parse_qs
                qs = parse_qs(urlparse(_u_str).query)
                mode = qs.get("mode", ["video"])[0]
                vid = qs.get("vid", [""])[0]
                if vid:
                    cb = (lambda msg: s.app_ref.run_js(f"window.__dlNotify&&window.__dlNotify('{msg}')")) if s.app_ref else None
                    start_bg_download(mode, f"https://youtube.com{vid}", cb)
                return
            u=i.requestUrl();h=u.host().lower();p=u.path().lower()
            if any(d in h for d in ADS) or any(k in p for k in AD_PATHS):i.block(True)
class TVBoxApp(QMainWindow):
    def __init__(s):
        super().__init__();s.setWindowFlags(Qt.FramelessWindowHint);s.showFullScreen();s.cur_url=TV_URL
        s.setStyleSheet("QMainWindow{background:#090a0f}QFrame#Dock{background:rgba(24,26,34,242);border-radius:24px;border:2px solid rgba(255,255,255,35)}QPushButton{background:rgba(255,255,255,14);color:#f5f5f7;border-radius:16px;padding:11px 16px;font:bold 14px sans-serif;border:2px solid transparent}QPushButton:focus,QPushButton:hover{background:#0a84ff;color:#fff;border:2px solid #ffffff}QLineEdit{background:#14161f;color:#fff;border-radius:16px;padding:11px 16px;font:15px sans-serif;border:2px solid rgba(255,255,255,35)}QLineEdit:focus{border:2px solid #32d74b}")
        c=QWidget();s.setCentralWidget(c);l=QVBoxLayout(c);l.setContentsMargins(0,0,0,0);l.setSpacing(0)
        if not IS_ANDROID:
            prof=QWebEngineProfile.defaultProfile();prof.setHttpUserAgent(TV_UA);prof.settings().setAttribute(QWebEngineSettings.PlaybackRequiresUserGesture,False)
            s.blk=AdB(s);prof.setUrlRequestInterceptor(s.blk)
            sc=QWebEngineScript();sc.setName("TVCore");sc.setSourceCode(JS);sc.setInjectionPoint(QWebEngineScript.DocumentCreation);sc.setWorldId(QWebEngineScript.MainWorld);prof.scripts().insert(sc)
            s.v=QWebEngineView();s.v.urlChanged.connect(lambda q:setattr(s,"cur_url",q.toString()));l.addWidget(s.v,1);s.v.setUrl(QUrl(TV_URL))
        else:s.init_android_wv()
        s.dock=QFrame(c);s.dock.setObjectName("Dock");s.dock.setGeometry(40,22,1200,76)
        dl=QHBoxLayout(s.dock);dl.setContentsMargins(14,10,14,10);dl.setSpacing(8)
        s.inp=QLineEdit();s.inp.setPlaceholderText("Kumanda / Klavye ile TV'de Ara...");s.inp.returnPressed.connect(s.search_tv)
        s.dlb=QPushButton("⬇️ İndir");s.dlb.setStyleSheet("background:#e62117;color:#fff;border-radius:16px;padding:11px 16px;font:bold 14px sans-serif");s.dlb.clicked.connect(s.dl_media)
        for tx,fn in [("🏠 Ana",lambda:s.load_u(TV_URL)),("◀ Geri",s.go_back),("⏪ -10s",lambda:s.run_js("window.__seek&&window.__seek(-10)")),("⏯ Oynat",lambda:s.run_js("(()=>{const v=document.querySelector('video');if(v)v.paused?v.play():v.pause()})()")),("⏩ +10s",lambda:s.run_js("window.__seek&&window.__seek(10)")),("🖼️ PiP",lambda:s.run_js("window.__pip&&window.__pip()"))]:
            b=QPushButton(tx);b.clicked.connect(fn);dl.addWidget(b)
        dl.addWidget(s.dlb);dl.addWidget(s.inp,1);b_cls=QPushButton("✕");b_cls.clicked.connect(s.tog_dock);dl.addWidget(b_cls);s.dock.hide()
    def init_android_wv(s):
        @run_on_ui_thread
        def _setup():
            act=autoclass("org.kivy.android.PythonActivity").mActivity
            WV=autoclass("android.webkit.WebView");WVC=autoclass("android.webkit.WebViewClient");LP=autoclass("android.widget.FrameLayout$LayoutParams")
            s.awv=WV(act);st=s.awv.getSettings();st.setJavaScriptEnabled(True);st.setDomStorageEnabled(True);st.setMediaPlaybackRequiresUserGesture(False);st.setUserAgentString(TV_UA)
            s.awv.setWebViewClient(WVC());act.addContentView(s.awv,LP(-1,-1));s.awv.loadUrl(TV_URL)
            s.tm=QTimer(s);s.tm.timeout.connect(lambda:s.run_js(JS));s.tm.start(800)
        _setup()
    def load_u(s,u):
        s.cur_url=u
        if not IS_ANDROID:s.v.setUrl(QUrl(u))
        else:run_on_ui_thread(lambda:s.awv.loadUrl(u))()
    def go_back(s):
        if not IS_ANDROID:s.v.back()
        else:run_on_ui_thread(lambda:s.awv.goBack() if s.awv.canGoBack() else None)()
    def run_js(s,code):
        if not IS_ANDROID:s.v.page().runJavaScript(code)
        else:run_on_ui_thread(lambda:s.awv.evaluateJavascript(code,None))()
    def dl_media(s):
        s.dlb.setText("⏳ İniyor...")
        def _w():
            try:
                import yt_dlp
                out="/sdcard/Download" if IS_ANDROID else os.path.expanduser("~/İndirilenler");os.makedirs(out,exist_ok=True)
                with yt_dlp.YoutubeDL({"format":"best[ext=mp4]/best","outtmpl":f"{out}/%(title)s.%(ext)s","quiet":True}) as y:y.download([s.cur_url])
                QTimer.singleShot(0,lambda:s.dlb.setText("✅ İndi"))
            except:QTimer.singleShot(0,lambda:s.dlb.setText("⚠️ Hata"))
            QTimer.singleShot(2500,lambda:s.dlb.setText("⬇️ İndir"))
        threading.Thread(target=_w,daemon=True).start()
    def search_tv(s):
        q=s.inp.text().strip()
        if q:s.load_u(f"{TV_URL}#/results?q={q}");s.tog_dock()
    def tog_dock(s):
        show=not s.dock.isVisible();s.dock.setVisible(show)
        if show:
            w=min(1220,s.width()-40);x=(s.width()-w)//2
            s.an=QPropertyAnimation(s.dock,b"geometry");s.an.setDuration(300);s.an.setStartValue(QRect(x,-85,w,76));s.an.setEndValue(QRect(x,22,w,76));s.an.setEasingCurve(QEasingCurve.OutBack);s.an.start();s.inp.setFocus()
        elif not IS_ANDROID:s.v.setFocus()
    def keyPressEvent(s,e):
        k=e.key()
        if k in (Qt.Key_Menu,Qt.Key_F1,Qt.Key_Tab):s.tog_dock()
        elif k in (getattr(Qt, 'Key_AudioRewind', Qt.Key_Left),Qt.Key_PageDown,Qt.Key_J):s.run_js("window.__seek&&window.__seek(-10)")
        elif k in (getattr(Qt, 'Key_AudioForward', Qt.Key_Right),Qt.Key_PageUp,Qt.Key_L):s.run_js("window.__seek&&window.__seek(10)")
        elif k in (getattr(Qt, 'Key_MediaTogglePlayPause', Qt.Key_Space), Qt.Key_K):s.run_js("(()=>{const v=document.querySelector('video');if(v)v.paused?v.play():v.pause()})()")
        elif k in (Qt.Key_Escape,Qt.Key_Back) and s.dock.isVisible():s.tog_dock()
        else:super().keyPressEvent(e)
if __name__=="__main__":app=QApplication(sys.argv);w=TVBoxApp();w.show();w.raise_();w.activateWindow();sys.exit(app.exec())
