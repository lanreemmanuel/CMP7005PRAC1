# Hypertension population explorer
Educational aggregate analysis, not diagnosis or prediction.

## Run locally
Python 3.10+ recommended. From this directory:

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
jupyter notebook hypertension_analysis.ipynb
python -m streamlit run app.py
```

The executed notebook covers Tasks 1, 2 and 4. The app covers Task 3. The raw CSV remains unchanged; cleaned CSV retains numerical missing values deliberately. The app uses the same preprocessing functions as the notebook. Streamlit was unavailable in the build environment, so browser and interaction tests remain outstanding. Test all filters, empty selections, each variable, and small groups before presentation.

## GitHub (Task 5)
Local commits document project assembly, not a historical development timeline. Create a private empty GitHub repository, confirm permission to share the dataset, then run `git remote add origin YOUR_REPOSITORY_URL` and `git push -u origin main`. Do not publish patient-level data without authorization. If sharing is prohibited, remove data from the repository history before publishing, and distribute it separately. Insert the actual repository link in the notebook/report after publishing. No remote has been created.
