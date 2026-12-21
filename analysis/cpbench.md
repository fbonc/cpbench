1. Tasks, grouped by type

Classification

EHR:
In-hospital mortality (MIMIC-III, MIMIC-IV, and eICU at 6, 12, 24, 48 and 72 hours).
Readmission (MIMIC-III, MIMIC-IV).
Length-of-stay classes (MIMIC-III, MIMIC-IV, eICU).
Six EHRSHOT tasks: ICU, length of stay, readmission, lab anemia, new hyperlipidemia and new hypertension.
Signals:
TUAB abnormal EEG.
TUEV events.
PTB-XL superclass and heartbeat/MI.
Sleep staging on SHHS, Sleep-EDF (running) and ISRUC (running).
CHB-MIT seizure detection (held).
Imaging:
ChestX-ray14 binary.
COVID-19 radiography.
RSNA pneumonia.
ISIC 2019 skin lesions.
Text: clinical-note specialty (MedicalTranscriptions).
Shift settings:
MIMIC-IV to eICU.
eICU regions (midwest, northeast, south, west).
MIMIC-IV temporal shift.
ChestX-ray14 to MIMIC-CXR.

Multilabel and structured: ChestX-ray14, PTB-XL and MIMIC-IV phenotypes, plus drug recommendation on MIMIC-III, MIMIC-IV and eICU (the eICU one on sorted stays).

Ordinal: RetinaMNIST grading and an eICU length-of-stay ordinal task.

Regression

Length of stay on MIMIC-III, MIMIC-IV and eICU.
Age from ECG (PTB-XL) and from sleep EEG (Sleep-EDF).
Kidney function on MIMIC-IV ICU (YAIB), with the YAIB units held.
Running: the new model families and CV+/J+aB.

Forecasting: PTB-XL, Sleep-EDF and PhysioNet 2012 signal forecasting.

Survival

Single event:
SUPPORT2, GBSG, METABRIC.
Rotterdam overall survival and recurrence-free.
PBC, FLCHAIN, NWTCO.
TCGA RNA-seq.
MIMIC-IV ICU in-hospital survival.
Competing risks: Rotterdam, PBC and mgus2, at two horizons each. Done.

Segmentation: eight Medical Segmentation Decathlon tasks (hippocampus, prostate, spleen, heart, brain tumour, lung, pancreas, liver), plus ACDC and CHAOS (CT and MRI). UNETR and DynUNet are running.

Anomaly and novelty detection: leave-one-class-out on COVID radiography, ISIC and TUEV (7 held-out classes), plus the cross-site outlier settings.

Dynamic early warning: eICU mortality by horizon (the 6 to 72 hour tasks) and per-epoch sleep staging.

Generation:

Text, done: radiology findings to impression on MIMIC-IV-Note, with three generators and a judge, and conformal factuality.
EHR sequence generation: GPT-2 on MIMIC-IV, with no further models planned.
2. Datasets (about 40)
EHR: MIMIC-III, MIMIC-IV, MIMIC-IV ICU (YAIB), eICU, EHRSHOT.
Signals: TUAB, TUEV, PTB-XL, Sleep-EDF, ISRUC, SHHS (NSRR), CHB-MIT, PhysioNet 2012.
Imaging: ChestX-ray14, MIMIC-CXR (as a shift target), COVID-19 radiography, RSNA pneumonia, ISIC 2019, RetinaMNIST.
3D medical imaging: the eight MSD tasks above, ACDC, CHAOS.
Tabular and survival: SUPPORT2, GBSG, METABRIC, Rotterdam, PBC, FLCHAIN, NWTCO, mgus2, TCGA bulk RNA-seq.
Text: MedicalTranscriptions, MIMIC-IV-Note (radiology).
3. CP methods (44 classes)
Classification sets:
Nonconformity scores: LAC, APS, RAPS, SAPS, margin, top-k (one class, 9 configurations).
Class and group conditional: LABEL (and per-class), RC3P, SCRIB, cluster, neighborhood, group-conditional on sex, age and race, conditional calibration.
Other: RLCP, PAC conformal, ordinal APS, SelectiveLTT, covariate-shift KDE and KMM, label-shift BBSE and oracle.
Calibrated-mass sets: temperature scaling, histogram binning, Dirichlet, none (Venn-Abers dropped).
Risk control: CRC (FNR and miscoverage), LTT, LTT with drug-interaction loss, FavMac.
Regression: split, normalized, CQR, CV+, CV-minmax, jackknife+-after-bootstrap, EnbPI.
Online and time series: ACI (several variants), AgACI, DtACI, NexCP, SPCI, conformal PID (P and PI), and forecast intervals (ACI, normalized, step-wise, joint, Gaussian, uncorrected).
Survival: CSD, DR-COSARC, general-censoring (naive, focused, fused), cause-set conformal (weighted and unweighted).
Anomaly: conformal outlier detection with five scores (MSP, entropy, energy, Mahalanobis, kNN), each under three procedures (BH, Bonferroni, pointwise).
Generation: conformal language modeling (first-k, first-k with rejection, max, sum) and conformal factuality.
Baselines (not conformal): Gaussian residual interval, uncorrected quantile, full set, top-1, trivial randomized, fixed threshold.
4. Models (34 classes)
EHR: RNN, Transformer, RETAIN, EHRMamba, MLP, logistic regression, XGBoost, and RNN-v2 (GRU and LSTM for YAIB).
Drug recommendation: SafeDrug, GAMENet, MICRON, MoleRec.
Signals: ContraWR, SPaRCNet, BIOT.
Imaging: ResNet-18, DenseNet-121 and ViT-B/16 (through the Torchvision wrapper).
Text classification: BioBERT and ClinicalBERT.
Segmentation: 3D U-Net, SegResNet, UNETR (running), DynUNet (running).
Survival: SurvivalMDN, TrajSurv, LogisticHazard, DeepHit (single risk), and for competing risks MultinomialHazardCR, DeepHit-CR and Neural Fine-Gray.
Forecasting: last-value, linear, GRU, TCN and Transformer forecasters.
Generators: GPT-2 (EHR sequences), Qwen3.5-4B, Llama-3.2-3B and Phi-3.5 (text), with Gemma-3-27B as the judge.

Held or not yet run: CHB-MIT, the 23 YAIB units, and one XGBoost unit.