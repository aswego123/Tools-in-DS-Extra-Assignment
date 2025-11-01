from fastapi import FastAPI
import wikipedia

app = FastAPI()

@app.get("/")
async def get_wikipedia_url(topic: str):
    try:
        # Search for the topic to get the exact page title
        search_results = wikipedia.search(topic, results=1)
        
        if not search_results:
            return {"topic": topic, "url": "https://en.wikipedia.org/wiki/Main_Page"}
        
        # Get the page to retrieve the exact URL
        page = wikipedia.page(search_results[0], auto_suggest=False)
        
        return {"topic": topic, "url": page.url}
    except wikipedia.exceptions.DisambiguationError as e:
        # If there's ambiguity, take the first option
        try:
            page = wikipedia.page(e.options[0], auto_suggest=False)
            return {"topic": topic, "url": page.url}
        except:
            return {"topic": topic, "url": "https://en.wikipedia.org/wiki/Main_Page"}
    except:
        return {"topic": topic, "url": "https://en.wikipedia.org/wiki/Main_Page"}