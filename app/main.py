from extract_data_profile import * 
from fastapi import FastAPI, File, UploadFile

app = FastAPI()

@app.post('/uploadfile/')
async def upload_file(file: UploadFile = File(...)):
    print('start method')

    global data 
    if file.filename.endswith('.csv'):
        data = pd.read_csv(file.file)
    elif file.filename.endswith('.xlsx'):
        data = pd.read_excel(file.file)
    else: 
        return {'message': 'choose right file type'}

    profiler = DatasetProfiler(data)
    profile = profiler.build_profile()
    print(json.dumps(profile, indent=2, ensure_ascii=False))
    
    from dotenv import load_dotenv, find_dotenv
    load_dotenv()  # فایل .env رو می‌خونه و به os.environ اضافه می‌کنه
    print(find_dotenv())
    api_key = os.getenv("OPENROUTER_API_KEY")

    # To send to an LLM via OpenRouter:
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY not set — check your .env file")
    client = OpenRouterClient(api_key=api_key, model="openai/gpt-oss-20b:free")
    report = client.summarize_dataset(profiler.to_llm_summary())
    
    return {'detail': report}