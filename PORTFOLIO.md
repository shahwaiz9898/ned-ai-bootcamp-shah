# Building a portfolio across the AI Engineering Bootcamp

Use this guide when designing mini projects and module projects throughout the course. Students can choose their strongest work for GitHub and describe their own contributions on a résumé.

## Decide what students will own

| Design question | Mini project | Module project |
| --- | --- | --- |
| Who needs this? | One user with a specific task | A user completing an end-to-end workflow |
| What will students build? | One useful feature with a real input and a visible result | Connected features with input validation, error handling and a repeatable demo |
| What can students change? | A rule, algorithm or design choice they can explain | An independently designed extension that solves a problem they discovered |
| What proves it works? | A sample input, expected output and a test for a failure case | Automated tests, a comparison against a baseline or acceptance criteria, and a documented limitation |
| What can a reviewer try? | A short command or screenshot with sample data | Setup instructions, a runnable example and a short walkthrough from a clean checkout |

For each project brief, distinguish the starter code from the work students implement. Provide safe sample data, expected behavior and a way to check it. Leave room for students to make a meaningful choice and explain its consequences.

## Examples across modules

- **Python and APIs** — Turn a ticket tracker into a support queue. Have students implement priority sorting, test what happens when two tickets tie and demonstrate how an invalid update is handled.
- **Data engineering** — Let someone upload messy orders and download both a cleaned file and a rejection report. Account for every original row, then show that processing the same file twice produces consistent results.
- **Machine learning** — Compare a simple baseline with trained models. Show how they handle unseen inputs, report errors and explain when the model should be avoided.
- **Retrieval and AI applications** — Build a course question-answering tool with source passages. Include questions the material cannot answer. Evaluate source accuracy and unsupported answers using a small published test set.

## Module 3 · ChurnGuard

Use the [student guide](week3/day2/13_churnguard_starter/README.md) and [portfolio template](week3/day2/13_churnguard_starter/PORTFOLIO_TEMPLATE.md). Demonstrate how changing the threshold affects the review queue and disclose that the data is synthetic. Credit the supplied dashboard and show what you added.

## Before publishing

Run the project using only the instructions in its README. Remove secrets, personal records and data you cannot redistribute. Include sample inputs, screenshots or a demo, tests and a short explanation of one design decision. Credit the starter materials and identify your contribution.

For a résumé, state what you built, the technical approach and the result you verified. For example, “Built a Python order-cleaning pipeline that exports rejected rows with reasons and checks that every input row is accounted for.” Only include measured results you can reproduce.

## Sample briefs for text and ML

These examples illustrate how to apply the guide. The same expectations apply to other project topics.

### Mini project · NextWatch with automatic features

**User story** — I want to add a movie by writing its title and synopsis and immediately see similar movies. I should never have to type vector values.

1. Create a CSV with at least 20 original short movie descriptions. Give each film an ID. Include one blank description, two paraphrases and a title that occurs twice.
2. Build a Python function that turns descriptions into binary vectors using a shared vocabulary. Compare it against a TF-IDF vectorizer fitted once on the catalog. Use the same fitted vocabulary for incoming queries.
3. Show the top three matches in Streamlit. Exclude the selected ID, display which terms contributed to the result, and surface a useful message for empty or unknown terms.
4. Before looking at results, choose five query movies and mark which other films you would expect to match. Compare both methods by counting how many expected titles appear in the first three per query. Publish the counts, one failure and a proposed improvement. Explain why your personal judgments might differ from another viewer's.
5. Test repeated terms, blank input, tied scores, duplicate titles, self-matches and a catalog smaller than three films.

**Demo checkpoint** — Add a previously unseen synopsis live. Show how the features changed, then explain why the top result won. Include one query where the two methods disagree.

### Module project extension · TalentLens

**User story** — I want to understand the language of a job posting, see which requested terms appear in my résumé and explore the role category predicted from the posting.

Build two separate views. The comparison view shows term evidence, cosine and missing mentions. Label the score as document similarity. The classification view predicts a job family from the job description alone. Keep people out of the prediction target.

- Use fictional résumé excerpts. For classification, document the source and reuse rights for a labeled job-posting dataset. Record class counts. Remove explicit label fields and group duplicate postings before splitting.
- Reserve test data before fitting features. Compare a majority baseline, logistic regression and a decision tree with TF-IDF inside each training pipeline. Choose settings using validation results.
- Report held-out macro F1, a confusion matrix and three mistakes. Explain which role pairs were difficult to separate and why. Check how well the model performs when titles are removed.
- Save the fitted pipeline and reload it in a fresh process. Show that a new posting produces the same prediction before and after loading. Only load artifacts you trust.
- Include a model card with intended use, dataset limitations and unsupported uses. Demonstrate why overlap fails on paraphrases and negation. Keep personal documents out of source control.
