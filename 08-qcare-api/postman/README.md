# Test the API with Postman

Postman is an app for calling APIs by clicking instead of typing `curl`.

**Use the desktop app:** <https://www.postman.com/downloads/>. Your API must be running first (Milestone 2 or 4). Button names vary a little between Postman versions.

## 1. Make a request by hand

1. Open a new HTTP request (the **+** tab)
2. Change **GET** to **POST**
3. URL: `http://localhost:8000/predict`
4. Open **Body**, choose **raw**, and choose **JSON** in the dropdown
5. Paste the contents of `data/patient.json`
6. Click **Send**

Expect **200 OK** and `"probability": 0.6849`.

Now change `"age": 57` to `"age": 230` and Send again. Expect **422**.

| In Postman | In curl |
|---|---|
| POST dropdown | `-X POST` |
| URL box | `localhost:8000/predict` |
| Body > raw > JSON | `-H "Content-Type: application/json" -d @file` |

## 2. Import our ready-made tests

1. Click **Import** and drop in `QCare_API.postman_collection.json` from this folder
2. Open **QCare API - Session 5**, then click any request and **Send**
3. Look at the **Test Results** tab: green is good

| Folder 1: working service | Expect | Needs |
|---|---|---|
| Health check | 200 | Milestone 3 |
| Predict - real patient | 200 | Milestone 2 |
| Predict - three typos | 422 | Milestone 2 |
| Predict - missing field | 422 | Milestone 2 |
| Predict - extra field | 422 | Milestone 2 |
| Predict - wrong method | 405 | Milestone 2 |

Folder 2 is the broken service. Start it first:

```bash
QCARE_MODEL=missing.pkl uvicorn app.main:app --port 8001
```

Both requests expect **503** (after Milestone 3).

## 3. Run them all at once

Select folder **1. Working service**, click **Run**, then start the run. After Milestone 3 everything is green.

## 4. Test the cloud version

Click the collection name, open **Variables**, and change `baseUrl` from `http://localhost:8000` to your cloud address, such as `https://YOUR-SERVICE.onrender.com` (no `/` at the end). Save, then run again.

## Your turn

Homework asks for ten documented requests. Invent your own bad patients: negative days, `"gender": "f"`, an empty body.

## Problems

| You see | Fix |
|---|---|
| `Could not send request` / `ECONNREFUSED` | The API is not running, or the port is wrong |
| `405 Method Not Allowed` | Change GET to POST |
| 422 saying a valid dictionary is needed | Body must be **raw** and **JSON**, not Text |
| 422 `JSON decode error` | A missing quote, or a comma after the last line |
| Works with curl, not in Postman in a browser | Use the desktop app |
