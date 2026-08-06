# The Hub Bias Files 🚚📊
*Statistical Chi-Squared Test to detect and explain driver hub allocation bias in transportation networks*

<p align="center">
  <img
    align="center"
    src="framework_1.png"
    alt="Framework Overview"
    style="max-width: 100%; height: auto;"
  >
</p>

Lean Six Sigma (LSS) is a step-by-step approach to process improvement. 
This approach usually follows five steps 
(Define, Measure, Analyse, Improve and Control) for improving existing process problems with unknown causes.

In this project, we explore how Python can replace traditional software in the Analysis step to test hypotheses and understand what could improve the performance metrics of a specific logistics process.

### Scenario
You are the Inbound Transportation Manager of a small factory in the United States.
Your transportation network is simple; you have two routes:
- Route 1: coming from your northern regional hub (with difficult road conditions and heavy traffic)
- Route 2: coming from your southern regional hub (with no traffic and a beautiful modern road)

Transportation is managed by an external service provider with a fleet of three trucks (with three different drivers: D1, D2, D3).

<p align="center">
  <img
    align="center"
    src="framework_2.png"
    alt="Network Scenario Framework"
    style="max-width: 100%; height: auto;"
  >
</p>

#### Problem
When an order is allocated to the northern regional hub, the lead time to get the request accepted is 35% higher than the southern hub.

#### Question
Are there drivers avoiding being allocated to the north route as much as possible?

#### Experiment
We have analysed the shipments of the last **18 months** to build a **sample of 269 records**.

## Code
In this repository, you will find all the code used to perform the analysis.

### Files
- `Chi-Squared Test.ipynb` - Jupyter notebook with step-by-step analysis
- `chi_squared_test.py` - Standalone Python script
- `data/` - Folder containing input data (df_hub.xlsx)

### Getting Started
```bash
pip install -r requirements.txt
python chi_squared_test.py
```

### Dependencies
- pandas
- matplotlib
- scipy
- openpyxl

## Author & Attribution
Created and developed by [piku020505](https://github.com/piku020505).

