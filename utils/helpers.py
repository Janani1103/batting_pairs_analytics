import json
import os
import pandas as pd
import streamlit as st

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "dataset.csv")
PROCESSED_PATH = os.path.join(BASE_DIR, "data", "processed_data.csv")
CONFIG_PATH = os.path.join(BASE_DIR, "models", "model_config.json")
FIGURES_DIR = os.path.join(BASE_DIR, "assets", "figures")


def get_figure_path(filename: str) -> str:
    return os.path.join(FIGURES_DIR, filename)


@st.cache_data
def load_dataset() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH)


@st.cache_data
def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def get_short_archetype(name: str) -> str:
    if ":" in str(name):
        return str(name).split(":")[0].strip()
    return str(name)
