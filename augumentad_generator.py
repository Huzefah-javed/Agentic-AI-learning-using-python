import json
from google import genai
from google.genai import types
from dotenv import dotenv_values
from math import sqrt

config = dotenv_values(".env")
client = genai.Client(api_key=config["AI_KEY"])

file_name = "vector_store.json"

def cosineFun(vec_a, vec_b):
   dot_prd =0
   for chunk1, chunk2 in zip(vec_a, vec_b):
      dot_prd += chunk1*chunk2

   sum_sq_vec_a=0
   sum_sq_vec_b=0

   for chunk1, chunk2 in zip(vec_a, vec_b):
      sum_sq_vec_a += chunk1*chunk1
      sum_sq_vec_b += chunk2*chunk2

   return dot_prd/ (sqrt(sum_sq_vec_a)* sqrt(sum_sq_vec_b))

with open(file_name, "r", encoding="utf-8") as f:
   data =  json.load(f)
   prompt=input("Ask Ai: ")
   try:
      result = client.models.embed_content(
           model="gemini-embedding-001",
            contents=[prompt],
            config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT", 
            output_dimensionality=1536     
            )
        )
   except Exception as e:
      print("error comes!!")
      print(e)
   prompt_embedding = result.embeddings[0].values

   most_matched_embedding={}

   for chunk in data:
      value = cosineFun(prompt_embedding, chunk["embedding"])
      if(value >= most_matched_embedding.get("value", value)):
         most_matched_embedding={"value":value, "content": chunk["content"], "file_name": chunk["metadata"]["source_file"], "page_no":chunk["metadata"]["page_number"]}

print(most_matched_embedding["content"])

   



