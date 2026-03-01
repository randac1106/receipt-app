import streamlit as st
import anthropic
import base64
from PIL import Image
import io

st.set_page_config(page_title="領収書仕訳アプリ", page_icon="🧾", layout="centered")

st.title("🧾 領収書仕訳アプリ")
st.write("領収書の写真をアップロードすると、会計仕訳を自動作成します。")

api_key = st.text_input("Claude APIキーを入力", type="password", placeholder="sk-ant-...")

uploaded_file = st.file_uploader("領収書の画像をアップロード", type=["jpg", "jpeg", "png"])

if uploaded_file and api_key:
    image = Image.open(uploaded_file)
    st.image(image, caption="アップロードされた領収書", use_column_width=True)

    if st.button("仕訳を作成する"):
        with st.spinner("AIが分析中..."):
            img_bytes = io.BytesIO()
            image.save(img_bytes, format="JPEG")
            img_b64 = base64.standard_b64encode(img_bytes.getvalue()).decode("utf-8")

            client = anthropic.Anthropic(api_key=api_key)
            message = client.messages.create(
                model="claude-opus-4-5",
                max_tokens=1024,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/jpeg",
                                    "data": img_b64,
                                },
                            },
                            {
                                "type": "text",
                                "text": "この領収書を読み取って、日本の会計仕訳を作成してください。日付、金額、店名、科目（交際費、旅費交通費、消耗品費など）を判断して、借方・貸方の仕訳形式で出力してください。消費税も分けて表示してください。"
                            }
                        ],
                    }
                ],
            )

            st.success("✅ 仕訳が完成しました！")
            st.markdown("### 仕訳結果")
            st.write(message.content[0].text)
