import hmac, os, time
import streamlit as st
from core import (
    NOVAError, BASE_URL, MODEL, trim, route_model, run_agent_workflow,
    inspect_python_files, load_chat, save_chat
)

st.set_page_config(page_title="NOVA AI", page_icon="✦", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root { --ink:#e9edf5; --muted:#9aa6b8; --line:rgba(255,255,255,.09); }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background:radial-gradient(ellipse at 75% -15%,rgba(93,110,220,.16),transparent 38%),#090d14; color:var(--ink); }
.block-container { max-width:1160px; padding-top:2rem; padding-bottom:4rem; }
[data-testid="stSidebar"] { background:#0d131d; border-right:1px solid var(--line); }
h1,h2,h3 { font-family:'Manrope',sans-serif; letter-spacing:-.04em; }
h1 { font-size:2.45rem !important; font-weight:800 !important; }
p,li { color:#c6cfdd; }
.brand { font-family:'Manrope';font-size:1.2rem;font-weight:800;letter-spacing:.12em;color:#f5f7ff; }
.brand span { color:#9aa9ff; }
.eyebrow { color:#9aa9ff;text-transform:uppercase;letter-spacing:.18em;font-size:.72rem;font-weight:700; }
.subtle { color:var(--muted);font-size:1rem; }
.card { background:linear-gradient(145deg,rgba(24,33,48,.94),rgba(15,21,31,.96));border:1px solid var(--line);border-radius:16px;padding:1.05rem 1.15rem;min-height:108px; }
.card-title { font-family:'Manrope';font-weight:700;color:#f2f5fc;margin-bottom:.35rem; }
.card-copy { color:#9eabbd;font-size:.88rem;line-height:1.5; }
div.stButton>button[kind="primary"] { background:#8b9cff;border:0;color:#08101c;font-weight:700;border-radius:10px; }
.stTextArea textarea,.stTextInput input { background:#101824 !important;border-color:var(--line) !important;border-radius:10px !important;color:#edf1fa !important; }
hr { border-color:var(--line); }
</style>
""", unsafe_allow_html=True)

def secret(name, default=""):
    try: return st.secrets.get(name, os.getenv(name, default))
    except Exception: return os.getenv(name, default)

password = secret("NOVA_PASSWORD")
if not password:
    st.error("Güvenlik için Secrets bölümüne NOVA_PASSWORD ekle."); st.stop()
if not st.session_state.get("auth"):
    entered = st.text_input("Şifre", type="password")
    if entered and hmac.compare_digest(entered.encode(), password.encode()):
        st.session_state.auth = True; st.rerun()
    if entered: time.sleep(2); st.error("Şifre yanlış.")
    st.stop()

with st.sidebar:
    st.markdown('<div class="brand">✦ NOVA<span> AI</span></div>', unsafe_allow_html=True)
    st.caption("HYBRID INTELLIGENCE WORKSPACE")
    st.divider()
    page = st.radio("ÇALIŞMA ALANI", ["Görev merkezi", "Sohbet", "Sistem analizi"])
    st.divider()
    web_on = st.toggle("Görevlerde web araştırması", True)

st.markdown('<div class="eyebrow">PERSONAL AI WORKSPACE</div>', unsafe_allow_html=True)

def route_config():
    return route_model(secret("NOVA_CLOUD_API_KEY"), secret("NOVA_CLOUD_MODEL", MODEL),
                       secret("NOVA_CLOUD_BASE_URL", BASE_URL))

if page == "Görev merkezi":
    st.markdown('<h1>Fikrini işe dönüştür.</h1><div class="subtle">NOVA; modeli seçer, işi aşamalara böler, üretir ve çıktıyı eleştirel kontrolden geçirir.</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    for col, title, copy in zip(cols, ["Araştır", "Üret", "İyileştir"], ["Kaynakları ve fırsatları keşfet.", "İçerik, oyun ve yazılım projeleri oluştur.", "Eksikleri bul, kaliteyi artır."]):
        with col: st.markdown(f'<div class="card"><div class="card-title">{title}</div><div class="card-copy">{copy}</div></div>', unsafe_allow_html=True)
    st.write("")
    task = st.text_area("Görevin", height=145, placeholder="Örn. Yükselen bir video konusunu araştır, özgün bir konsept geliştir ve yayınlanmaya hazır içerik paketi hazırla.")
    kind = st.selectbox("Görev türü", ["Serbest görev", "Trend araştırması ve video paketi", "Oyun konsepti ve prototip", "Yazılım / uygulama geliştirme", "Yeni ürün veya teknoloji fikri", "İçerik ve marka paketi"])
    depth = st.select_slider("Çalışma derinliği", ["Hızlı", "Dengeli", "Derin"], value="Dengeli")
    if st.button("✦ Görevi başlat", type="primary", disabled=not task.strip()):
        try:
            cfg = route_config()
            with st.status("NOVA görev üzerinde çalışıyor…", expanded=True) as status:
                st.write(f"Kullanılacak motor: **{cfg['provider']}**")
                result = run_agent_workflow(task, kind, depth, cfg, web_on, st.write)
                status.update(label="Görev tamamlandı", state="complete", expanded=False)
            st.session_state["result"] = result["final"]
            st.session_state["plan"] = result["plan"]
            st.session_state["sources"] = result["sources"]
            st.session_state["provider_used"] = result["provider"]
        except NOVAError as e: st.error(str(e))
        except Exception as e: st.error(f"Beklenmeyen hata: {e}")
    if st.session_state.get("result"):
        st.divider()
        st.caption("Kullanılan motor: " + st.session_state.get("provider_used",""))
        st.subheader("Sonuç")
        st.markdown(st.session_state["result"])
        st.download_button("Sonucu Markdown olarak indir", st.session_state["result"], "nova_sonuc.md", "text/markdown")
        with st.expander("Plan ve kaynaklar"):
            st.markdown(st.session_state.get("plan",""))
            for s in st.session_state.get("sources",[]):
                if s.get("href"): st.markdown(f"- [{s.get('title','Kaynak')}]({s['href']}) — {s.get('body','')[:300]}")

elif page == "Sohbet":
    st.markdown('<h1>Birlikte düşünelim.</h1><div class="subtle">Bulut modelinle sohbet et.</div>', unsafe_allow_html=True)
    if "chat" not in st.session_state: st.session_state.chat = load_chat()
    chat = st.session_state.chat
    if chat and st.button("Sohbeti temizle"):
        chat.clear(); save_chat(chat); st.rerun()
    if chat:
        st.download_button("Sohbeti indir", "\n\n".join(f"**{m['role']}:** {m['content']}" for m in chat), "sohbet.md")
    for m in chat:
        with st.chat_message(m["role"]): st.markdown(m["content"])
    if prompt := st.chat_input("NOVA'ya bir şey sor…"):
        chat.append({"role": "user", "content": prompt})
        with st.chat_message("user"): st.markdown(prompt)
        try:
            cfg = route_config()
            with st.chat_message("assistant"):
                answer = st.write_stream(cfg["stream"](trim(chat),
                    "Sen NOVA adlı kişisel yapay zekâ asistanısın. Türkçe, açık ve dürüst yanıt ver.", .4))
            if not answer: raise NOVAError("Model boş yanıt döndürdü.")
            chat.append({"role": "assistant", "content": answer})
            save_chat(chat)
        except NOVAError as e:
            chat.pop(); st.error(str(e))

else:
    st.markdown('<h1>Sistem analizi</h1><div class="subtle">Python kaynaklarını incele ve teknik borç / güvenlik uyarılarını gör.</div>', unsafe_allow_html=True)
    st.info("Analiz yalnızca rapor üretir. NOVA kendi ana kodunu izinsiz değiştirmez. Güvenli öz-geliştirme için test, yedek ve onay adımı gerekir.")
    uploaded=st.file_uploader("Python dosyalarını yükle",type=["py"],accept_multiple_files=True)
    if st.button("Analiz et",type="primary",disabled=not uploaded):
        report=inspect_python_files({f.name:f.getvalue().decode("utf-8",errors="replace") for f in uploaded})
        st.markdown(report)
        st.download_button("Raporu indir",report,"nova_kod_analizi.md","text/markdown")

st.divider()
st.caption("NOVA AI · Bulut sürümü · Kod ve dosyalar çalıştırılmadan önce gözden geçirilmelidir.")
