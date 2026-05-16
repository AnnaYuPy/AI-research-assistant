import google.generativeai as genai

genai.configure(api_key="AIzaSyCVMYumHdwvPrTu_fNtlcBsvBf28UR1A74")

models = genai.list_models()

for model in models:
    print(model.name)