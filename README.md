# Project Setup Guide

## 1. Install Conda

Make sure you have Conda installed:

https://www.anaconda.com/download

After installation, verify it works from your terminal:

    conda info

If you see environment details, you're good to go.

## 2. Create the Environment

From the project root directory, run:

    conda env create -f environment.yml

This will set up all required dependencies.

## 3. Activate the Environment

    conda activate mpwatch

## 4. Install the Project in Editable Mode

    pip install -e .

# Task 1: Explore the Dataset

Once everything is set up:

1. Launch Jupyter / VS Code / your preferred notebook environment
2. Open:

    notebooks/explore.ipynb

3. Go through the notebook and:
   - Get familiar with the dataset structure
   - Code & run the initial exploratory data analysis

# Goal of This Step

By the end of this task, you should:
- Be comfortable navigating the dataset
- Understand the core columns and their meaning
- Have a rough intuition for data quality and structure