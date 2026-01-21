import os
import time
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_huggingface import HuggingFaceEmbeddings, HuggingFacePipeline
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from transformers import pipeline

class ScriptProcessor:
    def __init__(self):
        print("--- [Architect] Initializing Script Processor Engine ---")
        
        # 1. Initialize Embeddings at startup
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
        # 2. Optimized splitter for scripts
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=10000, 
            chunk_overlap=1500, 
            separators=["\n\n", "\n", " ", ""]
        )
        
        # 3. Memory storage
        self.vector_db = None

        # 4. Pre-load local LLM (FLAN-T5)
        print("--- [Architect] Loading local LLM (FLAN-T5) ---")
        pipe = pipeline(
            "text2text-generation", 
            model="google/flan-t5-large", 
            device=-1, 
            max_new_tokens=300,
            do_sample=True,      # Allows the model to be more descriptive
            temperature=0.7,    # Adds a bit of 'creative' logic while staying faithful
            top_p=0.95
        )
        self.llm = HuggingFacePipeline(pipeline=pipe)

    def ingest_script_from_bytes(self, file_content: bytes, filename: str):
        """Processes script from memory to bypass Windows file locks."""
        print(f"--- [Architect] Ingesting: {filename} ---")
        
        # Save bytes to a local file and immediately close it to ensure it's ready
        temp_filename = f"active_{filename}"
        try:
            with open(temp_filename, "wb") as f:
                f.write(file_content)
            
            # Use PyMuPDFLoader for high reliability
            loader = PyMuPDFLoader(temp_filename)
            pages = loader.load()
            
            chunks = self.splitter.split_documents(pages)
            print(f"--- [Architect] Successfully created {len(chunks)} chunks ---")
            
            # Initialize/Overwrite Vector Memory
            self.vector_db = InMemoryVectorStore.from_documents(
                chunks, 
                self.embeddings
            )
            
            # Cleanup temp file
            if os.path.exists(temp_filename):
                os.remove(temp_filename)
                
            return {"status": "success", "chunks": len(chunks)}
            
        except Exception as e:
            print(f"❌ Ingestion Error: {str(e)}")
            if os.path.exists(temp_filename):
                os.remove(temp_filename)
            raise e

    def get_coach_response(self, question):
        """Queries the current memory using a generalized analyst prompt."""
        if not self.vector_db:
            return "Error: No script has been uploaded to memory yet."

        print(f"--- [Architect] Analyzing Script for question: {question} ---")
        
        # Updated Template: No character_name variable required
        template = """You are an Expert Script Analyst. Your task is to analyze the provided script excerpts and answer the user's question.

DIRECTIONS:
1. Use the excerpts to explain character motivations and plot details.
2. If the excerpts show a character is acting or lying (like Akash), explain the subtext.
3. If you can find even partial evidence in the text, provide an analysis.
4. Only say you don't have the detail if the text is completely unrelated to the question.

SCRIPT EXCERPTS:
{context}

USER QUESTION: {question}

EXPERT ANALYSIS:"""
        
        prompt = ChatPromptTemplate.from_template(template)
        retriever = self.vector_db.as_retriever(search_kwargs={"k": 45})

        # Chain now only needs context and question
        chain = (
            {"context": retriever, "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )

        return chain.invoke(question)

    def reset_memory(self):
        self.vector_db = None
        print("--- [Architect] Memory Wiped ---")
        return {"message": "Memory cleared."}