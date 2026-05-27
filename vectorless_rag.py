from openai import AsyncOpenAI
from dotenv import load_dotenv
from pageindex import PageIndexClient
import os , time , json
import pageindex.utils as utils
import logging , copy
from async_lru import alru_cache 

##logger setup 
logger = logging.getLogger(__name__)

load_dotenv(override = True)

OPENAI_API_KEY  = os.getenv('openai_api_key')
PAGE_INDEX_API_KEY = os.getenv("pageindexapi_key")
doc_id = os.getenv("doc_id")
pi_client = PageIndexClient(api_key = PAGE_INDEX_API_KEY)

llm = AsyncOpenAI(api_key=OPENAI_API_KEY)

logger.info("Loading tree from PageIndex...")
tree = pi_client.get_tree(doc_id , node_summary= True)['result']
logger.info("Tree loaded successfully")
node_map = utils.create_node_mapping(tree)
tree_without_text = utils.remove_fields(
    copy.deepcopy(tree),
    fields=['text']
)

logger.info("Tree preprocessing completed")

##  LLM Call ##   
async def call_llm(query , model = "gpt-4o-mini" , temperature = 0):
    response = await llm.chat.completions.create(model = model ,temperature = temperature , 
                                              messages = [{"role" : "user" , 
                                                           "content" : query}])
    return response.choices[0].message.content.strip()

### Q/A ##
@alru_cache(maxsize = 128)
async def ask_que(query):
    
    search_prompt = f""" You are given a question and a tree structure of a document.search_prompt
                        Each node contains a node id , node title and a corresponding summary.
                        Your task is to find all the nodes which contains answer to the question. 
                        
                        Question : {query}
                        
                        Document Tree Structure : { json.dumps(tree_without_text , separators=(",", ":"))}
                        
                        Please reply in the following Json Format:
                        {{
                        
                            "node_list" : ["node1 , node4, ...]
                        }}
                        
                        Answer:
                        Directly return the final JSON structure. Do not output anything else.
                        """
    
    search_result = await call_llm(search_prompt)
    logger.info(f"Search result for query '{query}': {search_result}")
    search_result_json = json.loads(search_result)
    node_list = search_result_json['node_list']
    retrieved_nodes = "\n\n".join(node_map[node_id]['text'] for node_id in node_list)

    answer_prompt = f""" Answer the question based on the context.
                        Question : {query}
                        
                        Context : {retrieved_nodes}
                        
                        Please provide a concise and accurate answer based on the context provided.
                        
                        Answer:
                        """
    answer = await call_llm(answer_prompt)
    logger.info(f"Answer for query '{query}': {answer}")
    return answer








    