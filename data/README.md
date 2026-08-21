# Data

Competition data is intentionally not included in the public repository.

Expected local files are:

```text
data/
├── train.csv
├── test.csv
└── submission_template.csv
```

The local dataset contains 4,638,804 training rows and 1,159,701 test rows with five labels: `Benign`, `Brute Force`, `DDOS`, `DoS`, and `Infilteration`.

Before running a notebook or script, verify row counts, columns, `unique_id` order, missing values, infinity values, and the presence of `Timestamp`. Do not commit the data directory contents.
