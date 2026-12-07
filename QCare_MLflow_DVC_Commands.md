# QCare Tracking Lab: MLflow + DVC Commands

How to use this guide:

- Run the blocks **from top to bottom**, one command at a time. Don't run the whole file as a script, because some steps need you to edit code.
- `bash` blocks go in the **terminal**. `python` blocks are **code to paste into the named file**, in place of its matching `TODO`.
- Stay in the **repository root** with the **virtual environment active** (your prompt shows `(venv)`).
- `make verify` is the lab's progress checker. Run it wherever you see **Checkpoint**, and fix any failure before moving on.
- Line numbers are approximate. Search for `TODO: CRIO_TASK` if yours differ.

**Before you start, you need:** Git, Python 3, an SSH key added to your Crio GitLab account, and your `qcare.csv` file. On Windows, use WSL or the Crio workspace.

---

# Part 0: Setup

### 0.1 Get the project

```bash
# We check that Git knows our name and email, because commits fail without them
# Prints nothing? Set them: git config --global user.name "Your Name"
#                           git config --global user.email "you@example.com"
git config user.name; git config user.email

# We check that GitLab accepts our SSH key
# "Permission denied (publickey)"? Add your key in Crio GitLab first, or the next steps will fail
ssh -T git@gitlab.crio.do

# We create a workspace folder to keep the lab in one place (-p: no error if it already exists)
mkdir -p ~/workspace

# We move into it, so the project is downloaded here
cd ~/workspace

# We download our own copy of the lab repository
# >>> REPLACE the URL with YOUR repository's SSH URL from Crio GitLab <<<
git clone "<YOUR_REPO_SSH_URL>" qcare-tracking

# We move into the project: every command from here on runs from this folder
cd qcare-tracking
```

### 0.2 Pull the MLflow starter code

```bash
# We connect to the repository that holds the MLflow starter code ("stub")
# If the remote already exists, "add" fails and "set-url" corrects its URL instead
git remote add ME_QCARE_TRACKING_MODULE_MLFLOW_STUB git@gitlab.crio.do:ME_QCARE_TRACKING_STUBS/ME_QCARE_TRACKING_MODULE_MLFLOW_STUB.git 2>/dev/null \
  || git remote set-url ME_QCARE_TRACKING_MODULE_MLFLOW_STUB git@gitlab.crio.do:ME_QCARE_TRACKING_STUBS/ME_QCARE_TRACKING_MODULE_MLFLOW_STUB.git

# We check the saved URL: cat -A reveals hidden characters from copy-paste that would break the pull
# Expected: the URL followed by a single $ (Mac: use "cat -vet")
git config --get remote.ME_QCARE_TRACKING_MODULE_MLFLOW_STUB.url | cat -A

# We merge the starter code into our project
#   --allow-unrelated-histories : the two repositories share no common commit
#   --no-edit                   : accept the default merge message
#   --no-rebase                 : merge, rather than rewrite our history
git pull ME_QCARE_TRACKING_MODULE_MLFLOW_STUB master --allow-unrelated-histories --no-edit --no-rebase
```

### 0.3 Create the Python environment

```bash
# We create an isolated Python environment, so lab packages don't clash with our system's
python3 -m venv venv

# We activate it: python and pip now use this environment (repeat in every new terminal)
source venv/bin/activate

# We install the packages the lab needs
python -m pip install -r requirements.txt
```

### 0.4 Add the dataset

**Manual step:** copy your dataset to `data/raw/qcare.csv`.

```bash
# We confirm the dataset is in the right place and see which columns it has
make check-data
```

### 0.5 Set up MLflow

```bash
# We tell MLflow to store our runs in a local SQLite database file
# (lasts for this terminal only, so repeat it in every new terminal)
export MLFLOW_TRACKING_URI=sqlite:///mlflow.db

# We create the "qcare-readmission" experiment
# Think of an experiment as a folder that groups related runs: different algorithms,
# hyperparameters, datasets and features, all comparable in one place
python - <<'PY'
import mlflow
mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("qcare-readmission")
PY
```

Open a **second terminal** for the MLflow UI:

```bash
# We go to the project and set up this new terminal, because it starts fresh
cd ~/workspace/qcare-tracking
source venv/bin/activate
export MLFLOW_TRACKING_URI=sqlite:///mlflow.db

# We start the MLflow web UI. Leave it running, and open the link it prints in a browser
make ui
```

Return to the **first terminal** for everything else.

**Setup is done when:**

- [ ] The project contains `lab.yml`, `Makefile` and `src/prepare_data.py`
- [ ] The prompt shows `(venv)`
- [ ] `data/raw/qcare.csv` exists
- [ ] The MLflow UI loads

---

# Part 1: MLflow

## Milestone 1: Prepare the dataset

**Edit `src/prepare_data.py`** (around line 92):

```python
# We drop IDs (no predictive value) and leaky columns (they give away the answer)
df = df.drop(columns=ID_COLUMNS + LEAKY_COLUMNS, errors="ignore")

# We find the text columns, because models only understand numbers
text_columns = df.select_dtypes(include=["object", "category"]).columns.tolist()

# We one-hot encode them into 0/1 columns (drop_first removes a redundant column per category)
df = pd.get_dummies(df, columns=text_columns, drop_first=True, dtype=int)

# We fill missing numbers with the column median, which outliers don't distort
numeric_columns = df.select_dtypes(include="number").columns
df[numeric_columns] = df[numeric_columns].fillna(df[numeric_columns].median())
```

```bash
# We run the script to produce model-ready data
python src/prepare_data.py
```

**Checkpoint:** `make verify`

## Milestone 2: Train models and track each run

For each model we start a run, train, evaluate, and log the parameters, metrics, feature importance and model.

**Edit `src/train.py`, change 1** (around line 110):

```python
# We point MLflow at our database and choose the experiment to log into
mlflow.set_tracking_uri(TRACKING_URI)
mlflow.set_experiment(EXPERIMENT)
```

**Edit `src/train.py`, change 2:** inside the loop over models, **replace** the existing fit and evaluate lines. Keep the indentation shown.

```python
        # We open a separate run per model, so we can compare the models later
        with mlflow.start_run(run_name=run_name):
            # We log the settings used, and tag the run so we can filter by model type
            mlflow.log_params(params)
            mlflow.set_tag("model_family", run_name)

            # We train on the training set and score on the unseen test set
            model = Estimator(**params).fit(Xtr, y_train)
            metrics = evaluate(model, Xte, y_test)

            # We log the scores
            mlflow.log_metrics(metrics)

            # We save which features mattered most and attach the file to the run
            artifact_path = write_feature_importance(
                model,
                X_train.columns,
                Path(f"feature_importance_{run_name}.csv"),
            )
            if artifact_path:
                mlflow.log_artifact(artifact_path)

            # We save the trained model itself
            # cloudpickle is needed: MLflow 3's default format (skops) refuses tree-based models
            mlflow.sklearn.log_model(
                model,
                name="model",
                serialization_format=mlflow.sklearn.SERIALIZATION_FORMAT_CLOUDPICKLE,
            )
```

```bash
# We train all the models: each one becomes a run in MLflow
python src/train.py
```

Refresh the MLflow UI and open `qcare-readmission`. You should see one run per model.

**Checkpoint:** `make verify`

## Milestone 3: Pick the best model by recall

Recall matters here because missing a patient who will be readmitted is the costly mistake.

**Edit `src/select_best.py`:**

```python
# Line ~36: we connect to the database holding our runs
mlflow.set_tracking_uri(TRACKING_URI)

# Line ~40: we fetch every run in the experiment as a table
runs = mlflow.search_runs(experiment_names=[EXPERIMENT])

# Line ~51: we sort from highest to lowest score and take the top run
runs = runs.sort_values(metric_col, ascending=False)
best = runs.iloc[0]
```

```bash
# We run the selection to find the winner
python src/select_best.py
```

**Checkpoint:** `make verify`

## Milestone 4: Register the best model

The Model Registry gives the winning model an official name and version, so others can find and load it.

**Edit `src/register_model.py`:**

```python
# Line ~43: we connect to the database
mlflow.set_tracking_uri(TRACKING_URI)

# Line ~47: we register the winning run's model as a named, numbered version
result = mlflow.register_model(
    model_uri=f"runs:/{best['run_id']}/model",
    name=MODEL_NAME,
)

# Line ~52: we record why this model was chosen
client.update_model_version(
    name=MODEL_NAME,
    version=result.version,
    description=f"Best model selected by {best['deciding_metric']} "
                f"with score {best['value']:.3f}. "
                f"Model: {best['run_name']}.",
)

# Line ~54: we add an alias, so others can load the model without knowing its version number
client.set_registered_model_alias(
    name=MODEL_NAME,
    alias=ALIAS,
    version=result.version,
)

# Line ~56: we tag this version as validated
client.set_model_version_tag(
    name=MODEL_NAME,
    version=result.version,
    key="validated",
    value="true",
)
```

```bash
# We register the model (each run of this script creates a new version)
python src/register_model.py
```

**Checkpoint:** `make verify`. Your model also appears under **Models** in the UI.

## Save the MLflow work

```bash
# We stage only the files we changed
git add lab.yml src/prepare_data.py src/train.py src/select_best.py src/register_model.py

# We review what is about to be committed (press q to exit)
git diff --cached

# We commit, because the next part merges new code and needs our work saved first
git commit -m "Complete MLflow module"
```

---

# Part 2: DVC

Git is poor at storing large data files. DVC keeps the data in its own cache and gives Git a tiny **pointer file** (`qcare.csv.dvc`) containing the data's fingerprint.

> **What is MD5?** A checksum is a short fingerprint of a file: change one byte and it changes completely. MD5 is one way of computing it (32 characters), and DVC uses it to tell data versions apart. It is no longer secure for cryptography, but it is fine for spotting changed files.

## Pull the DVC starter code

```bash
# We store the module name, to reuse in the next two commands (same terminal)
export module_id=ME_QCARE_TRACKING_MODULE_DVC

# We connect to the repository that holds the DVC starter code (same add-or-fix pattern as before)
git remote add "${module_id}_STUB" "git@gitlab.crio.do:ME_QCARE_TRACKING_STUBS/${module_id}_STUB.git" 2>/dev/null \
  || git remote set-url "${module_id}_STUB" "git@gitlab.crio.do:ME_QCARE_TRACKING_STUBS/${module_id}_STUB.git"

# We merge it into our project
# A "CONFLICT" message here is EXPECTED: we fix it next
git pull "${module_id}_STUB" master --allow-unrelated-histories --no-edit --no-rebase
```

**Resolve the conflicts** (skip this block if the pull reported none):

```bash
# We list the conflicted files
# Expected: .gitignore, __CRIO__/metadata.json, utils/checks/module2_dvc.py
# If any OTHER file is listed, fix it by hand so you don't lose your own work
git diff --name-only --diff-filter=U

# We keep the incoming ("theirs") version, as these are lab files that the new module updates
git checkout --theirs -- .gitignore __CRIO__/metadata.json utils/checks/module2_dvc.py

# We mark the conflicts as resolved
git add .gitignore __CRIO__/metadata.json utils/checks/module2_dvc.py

# We finish the merge with the default message
git commit --no-edit
```

## Milestone 1: Track the raw dataset

```bash
# We turn on DVC in this project, which creates the .dvc folder
# "dvc: command not found"? Run: python -m pip install -r requirements.txt
dvc init

# We commit DVC's configuration, so everyone who clones the project gets it
git add .dvc .dvcignore
git commit -m "dvc init"

# We track the dataset: DVC caches the data and creates the pointer qcare.csv.dvc
dvc add data/raw/qcare.csv

# We tell Git to ignore the CSV itself, since DVC tracks it ("make verify" fails without this)
echo "/qcare.csv" > data/raw/.gitignore

# We stage the pointer and the ignore file (-f: in case the main .gitignore hides it)
git add data/raw/qcare.csv.dvc
git add -f data/raw/.gitignore

# We commit this version of the data
git commit -m "qcare dataset: raw"

# We tag the commit, so we can return to the raw data by name
git tag -a data-raw -m "QCare extract as uploaded"

# We push the commits and the tag to GitLab
git push origin master data-raw
```

**Confirm it worked:**

```bash
# 1. We check that DVC is set up and Git tracks its config. Expected: .dvc/config and similar
git ls-files .dvc

# 2. We check that Git does NOT track the data. Expected: prints NOTHING
git ls-files data/raw/qcare.csv

# 3. We check that Git DOES track the pointer. Expected: prints the .dvc path
git ls-files data/raw/qcare.csv.dvc

# 4. We see which rule ignores the CSV. Expected: data/raw/.gitignore
git check-ignore -v data/raw/qcare.csv

# 5. We compare the fingerprint saved in the tag with the actual file. Expected: the same md5
git show data-raw:data/raw/qcare.csv.dvc
md5sum data/raw/qcare.csv        # Mac: md5 data/raw/qcare.csv

# 6. We confirm DVC sees no changes. Expected: "Data and pipelines are up to date."
dvc status
```

**Checkpoint:** `make verify`

## Milestone 2: Clean the dataset

**Edit `src/clean_data.py`:**

```python
    # We remove exact duplicate rows, so no record is counted twice
    df = df.drop_duplicates()

    # We trim spaces and lowercase text, so "Male", "male " and "MALE" become one category
    for col in text_columns:
        df[col] = df[col].apply(
            lambda value: value.strip().lower() if isinstance(value, str) else value
        )

    # We fill missing numbers with each column's median
    for col in numeric_columns:
        df[col] = df[col].fillna(df[col].median())
```

```bash
# We clean the data
python src/clean_data.py

# We read the report to see what changed
cat reports/clean_report.txt

# We record the cleaned data: the pointer gets a new md5, and the raw version stays in DVC's cache
dvc add data/raw/qcare.csv

# We commit the updated pointer
git add data/raw/qcare.csv.dvc
git commit -m "qcare dataset: cleaned"

# We tag the cleaned version
git tag data-clean
```

**Checkpoint:** `make verify`

## Milestone 3: Build features

**Edit `src/build_features.py`:**

```python
    # We drop identifiers, which have no predictive value
    df = df.drop(columns=ID_COLUMNS, errors="ignore")

    # We drop leaky columns, which give away the answer
    df = df.drop(columns=LEAKY_COLUMNS, errors="ignore")

    # For each feature below, we try several column names, as extracts name them differently

    # We flag long stays: more than 7 days in hospital
    los_col = next(
        (c for c in ["los_days", "length_of_stay", "length_of_stay_days"]
         if c in df.columns),
        None,
    )
    if los_col:
        df["long_stay"] = (
            pd.to_numeric(df[los_col], errors="coerce") > 7
        ).astype(int)

    # We flag frequent patients: 2 or more previous admissions
    prior_col = next(
        (c for c in ["n_prev_admit", "previous_admissions",
                     "prior_admissions", "num_previous_admissions"]
         if c in df.columns),
        None,
    )
    if prior_col:
        df["high_utiliser"] = (
            pd.to_numeric(df[prior_col], errors="coerce") >= 2
        ).astype(int)

    # We flag patients with several other illnesses: Charlson index of 3 or more
    comorbidity_col = next(
        (c for c in ["charlson_idx", "charlson_index", "comorbidity_index"]
         if c in df.columns),
        None,
    )
    if comorbidity_col:
        df["high_comorbidity"] = (
            pd.to_numeric(df[comorbidity_col], errors="coerce") >= 3
        ).astype(int)
```

```bash
# We build the features
python src/build_features.py

# We check which columns were dropped and added
cat reports/features_report.txt

# We record the feature-engineered data as the third version
dvc add data/raw/qcare.csv

# We commit the updated pointer
git add data/raw/qcare.csv.dvc
git commit -m "qcare dataset: features"

# We tag this version
git tag -a data-features -m "ids and leakage dropped, derived features, encoded"

# We compare all three versions. Expected: three DIFFERENT md5 values
for t in data-raw data-clean data-features; do
  echo "$t"
  git show "$t:data/raw/qcare.csv.dvc" | grep "md5:"
done
```

**Checkpoint:** `make verify`

## Milestone 4: Compare versions and restore the raw data

```bash
# We make sure the reports folder exists
mkdir -p reports

# We compare the raw and feature versions: tee shows the result AND saves it to a file
dvc diff data-raw data-features | tee reports/dvc_diff.txt

# We bring back the raw version's POINTER from Git
git checkout data-raw -- data/raw/qcare.csv.dvc

# We bring back the raw DATA: DVC reads the pointer and restores the matching CSV from its cache
dvc checkout
```

**Checkpoint:** `make verify`

That is the point of DVC: **Git remembers which version, and DVC brings back the data.**

---

# If something goes wrong

| What you see | What to do |
|---|---|
| `destination path already exists` when cloning | You already cloned it. Run `cd ~/workspace/qcare-tracking` and continue. |
| `command not found` or `ModuleNotFoundError` in a new terminal | `cd ~/workspace/qcare-tracking`, then `source venv/bin/activate`, then `export MLFLOW_TRACKING_URI=sqlite:///mlflow.db` |
| The UI shows no runs | Check that both terminals are in the repository root, and that `MLFLOW_TRACKING_URI` is set in both |
| `IndentationError` | Your pasted code must line up with the code around it. Use spaces, not tabs. |
| A `NameError` in pasted code | Your starter file uses a different variable name. Change the pasted code to match it. |
| Pandas, cloudpickle or `no artifacts at artifact path 'model'` **warnings** | Safe to ignore. Only errors matter. |
| `nothing to commit` | That step is already saved. Continue. |
| `output 'data/raw/qcare.csv' is already tracked by SCM` on `dvc add` | `git rm --cached data/raw/qcare.csv`, then `git commit -m "Stop tracking csv in git"`, then repeat `dvc add` |
| `tag 'data-raw' already exists` | If your new commit is the right one, repeat the tag command with `-f` (for example `git tag -f -a data-raw -m "QCare extract as uploaded"`). If already pushed: `git push -f origin data-raw` |
| `clean_data.py` or `build_features.py` gave a wrong result, and you haven't run `dvc add` yet | `dvc checkout --force data/raw/qcare.csv.dvc` restores the previous version. Fix the script and run it again. |
| You want the feature data back after Milestone 4 | `git checkout data-features -- data/raw/qcare.csv.dvc`, then `dvc checkout` |

**Don't delete the `.dvc` folder.** It holds the only copy of your earlier data versions.
