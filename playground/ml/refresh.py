"""Run with the Week 3 environment after changing the class data or examples.
The browser only needs the generated numbers, never Python or a model download.
"""
import json
from pathlib import Path
import runpy

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import f1_score, silhouette_score
from sklearn.model_selection import StratifiedKFold, train_test_split, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

HERE = Path(__file__).resolve().parent
WEEK = HERE.parents[1] / 'week3'
data = {}


def lesson(chapter, number):
    day = 1 if chapter < 5 else 2
    path, = WEEK.glob(f'day{day}/{chapter:02}_*/{number:02}_*.py')
    return runpy.run_path(str(path))


def weights(model):
    return [*model.coef_.flatten(), float(model.intercept_.item())]


def scaling(scaler):
    return [scaler.mean_.tolist(), scaler.scale_.tolist()]


def tree_rules(model):
    t = model.tree_

    def node(i):
        if t.children_left[i] == -1:
            counts = t.value[i, 0]
            return float(counts[1] / counts.sum())
        return [int(t.feature[i]), float(t.threshold[i]),
                node(t.children_left[i]), node(t.children_right[i])]

    return node(0)


students = lesson(1, 2)['STUDENTS']
pool, test = train_test_split(students, test_size=.2, random_state=42)
train, val = train_test_split(pool, test_size=.25, random_state=42)
data['splits'] = [group.student_id.tolist() for group in (train, val, test)]
columns = ['hours_studied', 'practice_tests']
line = LinearRegression().fit(pool[columns], pool.exam_score)
data['baseline'] = [pool.exam_score.median(), test.exam_score.tolist(),
                    line.predict(test[columns]).tolist()]
audit = lesson(1, 3)
orders = pd.read_csv(next(WEEK.glob('day1/01*/data/delivery_late.csv')))
train, val, test = audit['split_orders'](orders)
report, line, _ = audit['run_audit'](train, val)
data['checkout'] = [report.iloc[:, 1].tolist(), weights(line)]

intro = lesson(2, 1)
rows = intro['STUDENTS']
subset, _ = train_test_split(rows, test_size=.2, random_state=42)
data['firstFit'] = [weights(LinearRegression().fit(t[intro['FEATURES']], t.exam_score))
                    for t in (subset, rows)]
raw, clean, results, models, sizes = lesson(2, 3)['train_and_compare']()
data['marks'] = weights(list(models.values())[1])
data['clean'] = [len(raw), len(clean), *sizes, *results.iloc[:, 1].tolist()]
_, _, log, X, y, _ = lesson(3, 2)['train_and_compare']()
data['pass'] = weights(log)
data['exam'] = [[*row, int(label), float(prob)] for row, label, prob in
                zip(X.values.tolist(), y, log.predict_proba(X)[:, 1])]

loans = lesson(4, 1)
df = loans['APPLICANTS']
X, y = df[loans['FEATURES']], df.approved
a, b, c, d = train_test_split(X, y, test_size=.25, stratify=y, random_state=42)
data['applicants'] = df.loc[a.index].values.tolist()
data['depths'] = []
for depth in (1, 2, 3, None):
    tree = DecisionTreeClassifier(max_depth=depth, random_state=42).fit(a, c)
    data['depths'].append([tree_rules(tree), f1_score(c, tree.predict(a)),
                           f1_score(d, tree.predict(b))])
forest = RandomForestClassifier(n_estimators=50, random_state=42).fit(a, c)
data['forest'] = [tree_rules(t) for t in forest.estimators_]
data['samples'] = [s.tolist() for s in forest.estimators_samples_]
data['arena'] = [f1_score(d, m.fit(a, c).predict(b)) for m in
                 (DummyClassifier(strategy='most_frequent'), LogisticRegression(max_iter=1000), tree, forest)]

emp = lesson(5, 1)['EMPLOYEES']
data['employees'] = json.loads(emp.to_json(orient='values'))
data['medians'] = emp[['age', 'salary_pkr']].median().tolist()
loan_df, pipe, _, search = lesson(5, 3)['train_and_tune']()
num = pipe[0].named_transformers_['num']
cat = pipe[0].named_transformers_['cat']
data['prep'] = [num[0].statistics_.tolist(), *scaling(num[1]), cat[0].statistics_[0],
                cat[1].categories_[0].tolist(), weights(pipe[-1])]
X, y = loan_df[['income_k', 'credit', 'city']], loan_df.approved
cv = StratifiedKFold(n_splits=4, shuffle=True, random_state=42)
data['folds'] = [[(v+1).tolist(), X.iloc[t].credit.median()] for t, v in cv.split(X, y)]
data['logcv'] = cross_val_score(pipe, X, y, cv=cv, scoring='f1').tolist()
data['grid'] = [[params['model__max_depth'], params['model__min_samples_leaf'],
                *[search.cv_results_[f'split{i}_test_score'][j] for i in range(4)]]
                for j, params in enumerate(search.cv_results_['params'])]

cluster = lesson(6, 2)
df, _, _ = cluster['fit_shopper_clusters']()
X = df[cluster['FEATURES']]
data['shoppers'] = X.values.tolist()
scaler = StandardScaler().fit(X)
data['shopScale'] = scaling(scaler)
data['groups'] = []
for k in range(2, 6):
    for scaled in (False, True):
        rows = scaler.transform(X) if scaled else X.values
        model = KMeans(n_clusters=k, random_state=42, n_init='auto').fit(rows)
        centres = model.cluster_centers_
        data['groups'].append([k, scaled, model.labels_.tolist(),
            (scaler.inverse_transform(centres) if scaled else centres).tolist(),
            model.inertia_, silhouette_score(rows, model.labels_)])

saved = lesson(7, 1)
df = saved['TRAIN_LOANS']
pipe = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
pipe.fit(df[saved['FEATURES']], df.approved)
data['saved'] = [*scaling(pipe[0]), weights(pipe[1])]
data['audit'] = lesson(7, 2)['AUDIT_DATA'][['zone','actual_late','pred_late']].values.tolist()

audit_rows = pd.read_csv(next(WEEK.glob('day2/07*/data/audit_orders.csv')))
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
model.fit(audit_rows[['distance_km', 'is_rainy']], audit_rows.actual_late)
data['auditModel'] = [*scaling(model[0]), weights(model[1])]

# Replay the starter's validation comparison. Keep the final test rows sealed.
ref = runpy.run_path(str(next(WEEK.glob('day2/08*/pipeline.py'))))
df = ref['add_domain_features'](pd.read_csv(next(WEEK.glob('day2/08*/data/delivery_orders.csv'))))
X, y = df[ref['SAFE_FEATURES']], df.is_late
pool, _, labels, _ = train_test_split(X, y, test_size=.2, random_state=42, stratify=y)
a, b, c, d = train_test_split(pool, labels, test_size=.25, random_state=42, stratify=labels)
data['delivery'] = [d.tolist()]
data['newOrders'] = pd.read_csv(next(WEEK.glob('day2/08*/data/new_orders.csv'))).values.tolist()
best = -1
for clf in (DummyClassifier(strategy='most_frequent'), LogisticRegression(max_iter=1000),
            DecisionTreeClassifier(max_depth=3, random_state=42),
            RandomForestClassifier(n_estimators=100, random_state=42)):
    pipe = ref['build_pipeline'](clf).fit(a, c)
    data['delivery'].append(pipe.predict_proba(b)[:, 1].tolist())
    score = f1_score(d, pipe.predict(b))
    if score > best and not isinstance(clf, DummyClassifier):
        best = score
        data['winner'] = len(data['delivery'])-2
        data['fresh'] = pipe.predict_proba(pd.DataFrame(data['newOrders'], columns=X.columns))[:, 1].tolist()
    if isinstance(clf, LogisticRegression):
        data['importance'] = []
        for col in b.columns:
            shuffled = b.copy()
            shuffled[col] = b[col].sample(frac=1, random_state=42).to_numpy()
            data['importance'].append([col, score, f1_score(d, pipe.predict(shuffled))])

HERE.joinpath('examples.js').write_text('// Generated by refresh.py from Week 3.\nconst examples = ' +
    json.dumps(data, allow_nan=False, indent=1) + ';\n', encoding='utf8')
