---
title: Azərbaycan SI Strategiyası RAG
colorFrom: red
colorTo: gray
sdk: docker
pinned: false
---

# Azərbaycan SI Strategiyası — RAG Pipeline

Azərbaycan Respublikasının 2025–2028-ci illər üçün süni intellekt strategiyasını analiz edən Retrieval-Augmented Generation (RAG) sistemi. Sual ver, sənədə əsaslanan cavab al.

---

## RAG nədir və niyə istifadə etdik?

Böyük dil modelləri (LLM) öyrədildiyi tarixdən sonrakı məlumatları bilmir və spesifik sənədlər haqqında cavab verə bilmir. Bu problemi həll etmək üçün 3 əsas yanaşma var:

| Yanaşma | İzah | Niyə seçmədik? |
|---|---|---|
| Fine-tuning | Modeli yeni sənədlərlə yenidən öyrədirik | Bahadır, GPU tələb edir, sənəd dəyişəndə yenidən öyrətmək lazımdır |
| Prompt Engineering | Bütün sənədi birbaşa prompt-a əlavə edirik | Sənəd çox böyükdür, context window-a sığmır |
| RAG | Sənədi saxlayırıq, sual gəldikdə lazımlı hissəni tapıb LLM-ə veririk | Ucuz, sürətli, sənəd dəyişəndə yalnız vector store-u yeniləmək kifayətdir |

---

## Sistem Arxitekturası
strategy.doc
|
v
[ Chunking ]            Sənəd 500 simvollıq parçalara bölünür (50 simvol overlap)
|
v
[ Embedding ]           Hər chunk 384 ölçülü vektora çevrilir
|
v
[ FAISS Index ]         Vektorlar lokalda saxlanılır
|
[Sual daxil olur]
|
v
[ Similarity Search ]   Cosine Similarity ilə Top-10 chunk tapılır
|
v
[ Reranking ]           Cross-Encoder ilə Top-10 yenidən qiymətləndirilir, Top-3 seçilir
|
v
[ Llama 3.3 70B ]       Yalnız Top-3 chunk-a əsasən Azərbaycan dilində cavab yaradılır

---

## Texnologiyalar

### Backend

FastAPI

Python-da backend framework. Niyə FastAPI?
- Async dəstəyi var — eyni anda çox sorğu idarə edə bilir
- Avtomatik API dokumentasiyası (/docs) yaradır
- Pydantic ilə data validasiyası daxildir
- AI/ML layihələrində sənaye standartıdır

Uvicorn

FastAPI-ni işlədən ASGI server. Nginx-ə alternativ deyil — FastAPI-nin özünü işlətmək üçün lazımdır.

---

### Chunking

python-docx

.doc/.docx fayllarını oxumaq üçün. Niyə bu?
- Xarici proqram (LibreOffice, pandoc) tələb etmir
- Windows, Mac, Linux-da eyni işləyir
- Deploy mühitlərində asanlıqla quraşdırılır

500 simvol / 50 overlap — niyə bu rəqəmlər?
- 500 simvol ≈ 2-3 cümlə, bir fikri tam əhatə edir
- 50 simvol overlap — chunk sərhədlərindəki mənalar kəsilmir
- Hüquqi sənədlər üçün optimal aralıqdır

---

### Embedding

sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

Chunk-ları vektora çevirmək üçün. Niyə bu model?
- Çoxdilli — Azərbaycan, Ərəb, Türk və 50+ dili dəstəkləyir
- Offline — internet olmadan işləyir, API ödənişi yoxdur
- Yüngül — 471MB, sürətli inference
- OpenAI Embeddings-ə alternativ olaraq pulsuz və açıq mənbəlidir

FAISS (Facebook AI Similarity Search)

Vektorları saxlamaq və axtarmaq üçün. Niyə FAISS?
- Facebook tərəfindən hazırlanmış, sürətli similarity search kitabxanası
- Milyonlarla vektor arasında millisaniyələrdə axtarış edir
- IndexFlatIP — normalized vektorlarda Inner Product = Cosine Similarity deməkdir

Cosine Similarity

İki vektorun arasındakı bucağa görə oxşarlıq ölçür. Məsafəyə deyil, istiqamətə baxır — embedding-lər üçün daha dəqiqdir.

---

### Reranking

cross-encoder/ms-marco-MiniLM-L-6-v2

Top-10 nəticəni yenidən qiymətləndirmək üçün. Niyə?

Bi-Encoder (embedding mərhələsi) sual və chunk-ı ayrı-ayrılıqda vektora çevirir — sürətlidir amma kobud nəticə verir. Cross-Encoder isə sual və chunk-ı birlikdə oxuyur — yavaşdır amma çox daha dəqiqdir.

Buna görə hibrid yanaşma istifadə edirik:
1. Bi-Encoder ilə sürətlə Top-10 tap
2. Cross-Encoder ilə yalnız bu 10-u dəqiq qiymətləndir, Top-3 seç

---

### LLM

Llama 3.3 70B (Groq API vasitəsilə)

Cavab generasiyası üçün. Niyə?
- Meta tərəfindən hazırlanmış, açıq mənbəli model
- 70 milyard parametr — yüksək keyfiyyətli cavablar
- Groq-un LPU (Language Processing Unit) çipi sayəsində son dərəcə sürətli inference
- Pulsuz API limiti gündəlik 14,400 sorğudur — bu layihə üçün kifayətdir

System Prompt strategiyası

LLM-ə yalnız verilən context-ə əsasən cavab verməsi tapşırılır. Beləliklə model öz biliklərinə deyil, yalnız sənədə əsaslanır — hallucination minimuma endirilir.

---

## Quraşdırma

git clone https://github.com/nuranium92/Strategy-AI.git
cd Strategy-AI
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

.env faylı yarat:
GROQ_API_KEY=your_api_key_here

Serveri işlət:
uvicorn app.main:app --reload

Brauzerə get: http://localhost:8000

---

## Layihə Strukturu

az-ai-strategy-rag/
├── app/
│   ├── main.py              FastAPI app, endpointlər
│   ├── rag/
│   │   ├── chunker.py       Sənədi oxuyub parçalara bölür
│   │   ├── embedder.py      Vektora çevirir, FAISS-də saxlayır
│   │   ├── reranker.py      Cross-Encoder ilə yenidən sıralayır
│   │   └── generator.py     Llama 3.3 70B ilə cavab yaradır
│   └── data/
│       └── strategy.doc     Sənəd
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── Dockerfile
├── requirements.txt
└── README.md

---

## Mənbə

Azərbaycan Respublikası Prezidentinin 19 mart 2025-ci il tarixli 530 nömrəli Sərəncamı ilə təsdiq edilmiş "Azərbaycan Respublikasının 2025–2028-ci illər üçün süni intellekt Strategiyası".