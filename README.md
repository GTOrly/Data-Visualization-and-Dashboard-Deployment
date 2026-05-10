# University Student Data Dashboard

This project analyzes a university dataset and presents the results through an interactive Streamlit dashboard.  
It was developed as part of a **Data Visualization and Dashboard Deployment** activity.

## Project Goal

The main goal is to explore university student data and visualize key indicators such as:

- Applications
- Admitted students
- Enrolled students
- Retention rate
- Student satisfaction
- Department-level enrollment

The project includes:

1. A **Colab notebook** for the initial analysis and development.
2. A **Streamlit app** for the interactive dashboard.
3. A **CSV dataset** used as the source of information.

---

## Repository Structure

```text
.
├── app.py
├── notebook.ipynb
├── university_student_data.csv
├── README.md
└── requirements.txt
```

---

## Requirements

Before running the project, make sure you have:

- Python 3.10 or higher
- pip installed
- The files from this repository downloaded locally

---

## Install Dependencies

Open a terminal inside the project folder and run:

```bash
pip install -r requirements.txt
```

If you do not have a `requirements.txt` yet, install the packages manually:

```bash
pip install streamlit pandas plotly
```

---

## How to Run the Dashboard

Follow these steps carefully:

### 1. Clone or download the repository
Download the repository to your computer or clone it using Git.

### 2. Open the project folder
Go to the folder where `app.py` is located.

### 3. Make sure the dataset is available
Verify that `university_student_data.csv` is in the same folder as `app.py`.

If the file is missing, the dashboard will not load correctly.

### 4. Start the Streamlit app
Run the following command:

```bash
streamlit run app.py
```

If that does not work, use:

```bash
python -m streamlit run app.py
```

### 5. Open the dashboard in your browser
Streamlit will show a local URL, usually:

```text
http://localhost:8501
```

Open that address in your browser to view the dashboard.

---

## What the Dashboard Includes

The app contains:

- Sidebar filters for **Year**, **Term**, and **Department**
- KPI cards for the main indicators
- Charts for retention and satisfaction trends
- Visualization of enrollment by department
- A data table with filtered records
- A download button for exporting filtered data

---

## Dataset Description

The dataset contains university records with the following fields:

- **Year**: academic year
- **Term**: Spring or Fall
- **Applications**: number of applications received
- **Admitted**: number of admitted students
- **Enrolled**: number of enrolled students
- **Retention Rate (%)**: retention percentage
- **Student Satisfaction (%)**: satisfaction percentage
- **Engineering Enrolled**: enrollment in Engineering
- **Business Enrolled**: enrollment in Business
- **Arts Enrolled**: enrollment in Arts
- **Science Enrolled**: enrollment in Science

---

## Notes

- The Colab notebook was used to build and test the analysis step by step.
- The Streamlit version reuses the same logic in an interactive format.
- In this dataset, Spring and Fall values appear very similar, so the strongest differences are usually seen across years.
- Department-level analysis is built using the four enrollment columns since the dataset does not include a single `Department` field.

---

## Suggested Workflow

If you want to reproduce the full project from scratch, follow this order:

1. Load the dataset in Colab.
2. Perform exploratory data analysis.
3. Create the required visualizations.
4. Transfer the logic to `app.py`.
5. Test the dashboard locally with Streamlit.
6. Add `README.md` and `requirements.txt`.
7. Upload the project to GitHub.
8. Write the final report for delivery.

---

## Author

Project developed for academic purposes.
