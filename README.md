# Industrial Drone & Hardware Technical Manual Assistant

Project 3 uses only the assigned AeroVantage X9 manual. Download the confidential PDF from Mirai under Project 3 and place it in the project folder as `aerovantage_x9_drone_manual_50p.pdf`. Keep the PDF and the database private.

## Run with Python 3.13

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-offline.txt
python offline_ingest.py
python offline_evaluate.py
python offline_ask.py
```

Type `quit` to exit. No API keys are needed. Keep any future secrets in .env.

## How it works

1. PyMuPDF reads each page independently. The script removes recurring headers and compliance boilerplate, then splits the text into 120-word windows with 20 words of overlap.
2. HashingVectorizer embeds individual words and adjacent word pairs in 2,048 dimensions. These local vectors measure vocabulary overlap. They can miss paraphrases.
3. ChromaDB saves the vectors, excerpts and one-based PDF page numbers in chroma_db. The PDF hash identifies the collection. Subsequent runs reuse it.
4. offline_ask.py embeds the question and retrieves up to eight chunks. It generates an extractive answer by selecting the sentence with the highest query term coverage, requiring at least 45%. Below that threshold it returns `{"answer": "[not found]", "sources": []}`. A matching sentence can still be irrelevant, so check the cited page.

The two-script layout follows [provks/GenAI](https://github.com/provks/GenAI/tree/main/rag). This version uses local extraction instead of Gemini.

## Assessment results

Expected answers were checked against the manual. The second run reused the database and produced identical output.

### Q1. What does the diagnostic LED pattern of three rapid red flashes followed by two solid amber flashes indicate on the X9 flight controller? 

**Expected** Primary IMU magnetometer calibration fault and compass interference lockout (ERR_IMU_MAG_07). 

**Actual** 3 Rapid Red Flashes followed by 2 Solid Amber Flashes: Indicates a Primary IMU Magnetometer Calibration Fault and Compass Interference Lockout (Error Code ERR_IMU_MAG_07). 

**Sources** [12] 

### Q2. Can the AeroVantage X9 be used for underwater sonar mapping at a depth of 50 metres? 

**Expected** [not found] 

**Actual** [not found] 

**Sources** [] 

### Q3. At what minimum per-cell voltage, in volts, does the X9 trigger a forced emergency Return-to-Home (RTH) landing? 

**Expected** 3.45 V per cell. 

**Actual** Stage 2 Forced Emergency Return-to-Home (RTH): Triggered automatically when any cell drops to a minimum threshold of 3.45 Volts per cell. 

**Sources** [29] 

### Q4. What is the maximum sustained wind speed at which the X9 is certified to operate safely? 

**Expected** 38 knots (70 km/h or 19.5 m/s). 

**Actual** The AeroVantage X9 is certified for safe industrial flight operations in maximum sustained wind speeds of 38 knots (equivalent to 70 km/h or 19.5 m/s). 

**Sources** [44] 

### Q5. Who is the current Chief Executive Officer of DJI Innovations? 

**Expected** [not found] 

**Actual** [not found] 

**Sources** [] 

## Execution output

The screenshot shows the standard output from `python offline_evaluate.py` opened in TextEdit. Each result includes its source pages. An empty list means the manual did not provide an answer.

![Five offline evaluation results with source pages 12, 29 and 44 and two missing answers](https://github.com/user-attachments/assets/fa38cd79-e11c-4d03-8285-490c6008746e)

## Optional LangChain and Gemini version

This version follows [the classroom example](https://github.com/provks/GenAI/tree/main/rag). The assessment results above use the offline version.


Download aerovantage_x9_drone_manual_50p.pdf from Mirai Project 3 into this folder. Use Python 3.13 or 3.14.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Set GEMINI_API_KEY in .env. The example uses updated Google model names. Use the Gemini path only if permitted to send the manual text to Google for embeddings and the retrieved excerpts for generation. For local processing, use the offline version above.

```sh
python ingest.py
python ask.py
python evaluate.py
```

## How it works

PyPDFLoader reads the pages. RecursiveCharacterTextSplitter produces chunks of up to 500 characters with up to 50 characters of overlap. GoogleGenerativeAIEmbeddings embeds them. Chroma stores the vectors in db/ and reuses them for the same PDF and embedding model.

For each question, the retriever supplies three chunks to a LangChain prompt. Gemini selects a direct quotation. StrOutputParser converts the response to text. The answer function verifies the quotation and returns the one-based page containing it. Unverified or missing answers return `{"answer": "[not found]", "sources": []}`. Exact matching may reject useful paraphrases.


## Gemini output

No live Gemini run recorded.
