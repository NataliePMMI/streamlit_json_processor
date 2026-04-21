
import io
import json

import pandas as pd
import streamlit as st


st.set_page_config(page_title="JSON Encrypted Customer ID Extractor", page_icon="🔐", layout="centered")


def extract_encrypted_customer_ids(uploaded_file):
    uploaded_file.seek(0)
    data = json.load(uploaded_file)

    omeda_rejected = data.get('usersRejectedByOmedaNotConverge', {})

    encrypted_customer_ids = [
        user_data['user']['EncryptedCustomerId']
        for user_data in omeda_rejected.values()
        if 'user' in user_data and 'EncryptedCustomerId' in user_data['user']
    ]

    df = pd.DataFrame(encrypted_customer_ids, columns=['Encrypted Customer ID'])

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False)
    output.seek(0)

    return df, output.getvalue()


st.title("JSON Encrypted Customer ID Extractor")
st.write("Upload a JSON file to extract `EncryptedCustomerId` values from `usersRejectedByOmedaNotConverge` and download them as Excel.")

uploaded_file = st.file_uploader("Upload JSON file", type=["json"])

if uploaded_file is not None:
    try:
        df, excel_bytes = extract_encrypted_customer_ids(uploaded_file)
        st.success(f"Extracted {len(df)} Encrypted Customer ID values.")
        st.write("Preview of extracted data:")
        st.dataframe(df.head(10), use_container_width=True)

        st.download_button(
            label="Download Excel",
            data=excel_bytes,
            file_name="output_file.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    except Exception as e:
        st.error(f"Error processing JSON file: {e}")
