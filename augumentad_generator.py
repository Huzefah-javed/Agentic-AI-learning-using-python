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

   most_matched_embedding=[]

   for chunk in data:
      value = cosineFun(prompt_embedding, chunk["embedding"])
      most_matched_embedding.append({"value":value, "content": chunk["content"], "file_name": chunk["metadata"]["source_file"], "page_no":chunk["metadata"]["page_number"]})

      most_matched_embedding.sort(key=lambda x: x["value"], reverse=True)


   gen_ai_prompt=f"You are an AI assistant, and I have built a RAG system. So you are assisting the user based on the context or content provided you. So you have to see the user query, and I will provide you the content as well. So you have to answer the user's question based on what is he asking for, and search in the content. If you found, then tell or explain  the answer in your words and u can add other information as well to support this content which is provided, u can give reasoning based on the content as well, and if not, then tell that I cannot answer that, I don't have information regarding that. That's it is that simple. You don't have to do anything else, or you have to don't generate anything by yourself. If the content is provided, answer accordingly. If not, then simply say I'm not uh, I don't have knowledge about that. Is it is that simple? Okay. So so the user query mostly about the uh, person whose name is Huzefa. So when he refers he or his, so he's referring to Huzefa. And uh, and uh, because the RAG system work over the PDF file of the person information and plz also mention page no and details mention in the metadata. Context:{most_matched_embedding[0], most_matched_embedding[1], most_matched_embedding[2]} User Question: {prompt}"

   response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=gen_ai_prompt
    )

   print("<===========AI Response============>")
   print(response.text)


