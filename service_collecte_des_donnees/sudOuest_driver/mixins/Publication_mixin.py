import logging
from typing import Generator, Optional, List, Dict, Any
from requests_html import HTML, HTMLSession
from urllib.parse import urljoin
import re
from datetime import datetime
from ..configs.defaults import BASE_URL
from pydantic import BaseModel

class PublicationMixin:
    class Pubs(BaseModel):
        """Modèle pour stocker les informations d'un article."""

        post_id: str
        author: str
        title: str
        description: str
        contenu: str
        date: str
        url: str
        image: List[str]
        number_of_comments: int
        model_computed_fields: List[str]

    def load_page(self, url: str)->Optional[HTML]: 
        """Charge une page et retourne son contenu HTML."""
        try:
            # print(f"Attempting to load page: {url}")
            response = self.get(url)
            response.raise_for_status()
            return response.html
        except Exception as e:
            logging.error(f"Erreur lors du chargement de la page {url}: {e}")
            return None
    
    def extract_article_data(self, page:any,since: Optional[str] = None)-> Dict[str, Any]:
        page = self.load_page(page)
        if page is None:
            return {}
        
        data = {
            "post_id": self.extract_post_id(page),
            "title": self.clean_text(self.extractArticleTitle(page)),
            "author": self.clean_text(self.extractArticleAuthor(page)),
            "description": self.clean_text(self.extractArticleDescription(page)),
            "content": self.clean_text(self.extractArticleContent(page)),
            "url":self.extract_article_url(page),
            "image_urls": self.extractArticleImage(page),
            "date": self.clean_text(self.extractArticleDate(page)),
            "number_of_comments": 0,  
            "comments_full": [] 

        }

        return data
        

    def extract_article_url(self, page: Any) -> str:
        """Extrait l'URL de l'article à partir de la balise <meta> avec la propriété 'al:web:url'."""
        try:
            meta_tag = page.find('meta[property="al:web:url"]', first=True)
            return meta_tag.attrs.get("content")
            
        except Exception as e:
            logging.error(f"Erreur lors de l'extraction de l'URL : {e}")
            return "URL non disponible"
        
    def extract_post_id(self,page:any)-> str:
        """Extrait l'ID de l'article."""
        try:
            article_id = page.find('meta[name="gsoi:article-id"]', first=True)
            if article_id:
                return article_id.attrs.get("content")
            else:
                print("id non disponible")
        except Exception as e:
            logging.error(f"Erreur lors de l'extraction de l'URL : {e}")
            return "id non disponible"
   
    def extractArticleTitle(self, page:any)-> str:
        title=page.find(".page-title")[0].text
        return title
    
    def extractArticleAuthor(self, page:any)-> str:
        author = page.find(
                'div.publishing-author-name',
                first=True).text if page.find(
                'div.publishing-author-name',
                first=True) else "Auteur non disponible"
        return author
    
    def extractArticleDescription(self, page:any)-> str:
        descriptions = [elem.text for elem in page.find(".article-description")]
        description = " ".join(descriptions)
        return description
        


    def extractArticleImage(self,page:any)-> List[str]:
      try:
        img_elements = page.find("img")
        images=[img_element.attrs.get(
                "src", "") if img_element else "Image non disponible" for img_element in img_elements
                ]
        return images
     
      except Exception as e:
            logging.error(f"Erreur lors de l'extraction des images : {e}")
            return "Image non disponible"
      
    def extractArticleContent(self,page:any)-> str:
        content = ""
                # Récupérer tous les éléments avec la classe 'full-content'
        full_contenu_elements = page.find('.full-content')

                # Joindre le texte de chaque élément trouvé dans full-contenu
        for element in full_contenu_elements:
                    content += element.text

        return content
      
    def extractArticleDate(self,page:any)-> str:
      try:
        date = page.find(
                'time', first=True).text if page.find(
                'time', first=True) else "Date non disponible"
        return self.parse_date(date) if date else "Date non disponible"
      except Exception as e:
            logging.error(f"Erreur lors de l'extraction de la date : {e}")
            return "Date non disponible"
      

    


    def fetch_and_yield_articles(self, search_url: str, nb_publications:int = 25, 
    since: Optional[str] = None) -> Generator[Dict[str, Any], None, None]:
        since_datetime = None
        if since:
            since_datetime = datetime.strptime(since, "%Y-%m-%d %H:%M")
        collected_posts = 0
        if search_url == BASE_URL:
            urls=self.get_articles_url(search_url,nb_publications)
        else:
            urls=self.extract_urls_from_search(search_url)

        if not urls:
                   return
        seen_posts = set() 
        for article_url in urls:
                if collected_posts >= nb_publications:
                    break
                article_data=self.extract_article_data(article_url)
                if article_data.get("date") and since_datetime:
                    article_datetime = datetime.strptime(article_data["date"], "%Y/%m/%d %H:%M")
                    article_datetime = article_datetime.replace(hour=0, minute=0)
                    if article_datetime <= since_datetime:
                        return

                if article_data:
                    post_id = article_data.get('post_id')
                    title = article_data.get('title')

                    post_identifier = (post_id, title)
                    if post_identifier not in seen_posts:
                        seen_posts.add(post_identifier)
                        yield article_data
                        collected_posts += 1
                        
                        
                                

    def get_articles_url(self, url: str, nb_articles: int = 25) -> List[str]:
        response=self.load_page(url)
        articles = response.find("article")[:nb_articles]
        if articles is None:
            logging.warning(f"pas d'articles trouvés")
        urls=[]
        for article in articles:
            article_url = self.extract_urls_from_home(article)
            if article_url and article_url != "URL non disponible":
                urls.append(article_url)
        return urls
    
    def get_articles_url_from_search(self, url: str) -> List[str]:
        response=self.load_page(url)
        articles = response.find("article")
        if articles is None:
            logging.warning(f"pas d'articles trouvés")
        return [self.extract_urls_from_search(article) for article in articles]
    
    def extract_urls_from_home(self,article: HTML) -> str:
        """Extrait l'URL complète de l'article."""
        try:
            link_element = article.find("h2.carousel-slide-title a")
            if link_element:
                relative_url = link_element[0].attrs.get("href", "")
                return urljoin(BASE_URL, relative_url) if relative_url else "URL non disponible"
            return "URL non disponible"
        except Exception as e:
            logging.error(f"Erreur lors de l'extraction de l'URL : {e}")
            return "URL non disponible"

    def extract_urls_from_search(self, url: any) -> List[str]:
        page = self.load_page(url)
        urls = []
        try:
            link_elements = page.find(".horizontal-article-list a")
            if link_elements:
                for link_element in link_elements:
                    if link_element:
                        relative_url = link_element.attrs.get("href", "")
                        full_url = urljoin(BASE_URL, relative_url) if relative_url else "URL non disponible"
                        urls.append(full_url)
                return urls
            else:
                return "Aucun élément '.horizontal-article-list a' trouvé"
        except Exception as e:
            logging.error(f"Erreur lors de l'extraction de l'URL : {e}")
            return "URL non disponible"

        

    def get_publications_from_search(self, pseudo: Optional[str] = None, type: str = 'page', nb_publications: int = 20, since: Optional[str] = None, cities: Optional[List[str]] = None, keywords: Optional[List[str]] = None , **kwargs : Any) -> Generator[Dict[str, Any], None, None]:

        if keywords is not None and all(keyword.strip() == "" for keyword in keywords):
            return
      
        if cities:
            for city in cities:
                if keywords:
                    for keyword in keywords:
                        search_url = f"{self.base_url}/recherche?q={keyword}&type=ART%3A&where={city}"
                        yield from self.fetch_and_yield_articles(search_url, nb_publications, since)
                else:
                    # Si pas de keywords, recherche uniquement par ville
                    search_url = f"{self.base_url}/{city}"
                    yield from self.fetch_and_yield_articles(search_url, nb_publications, since)
        elif keywords:
            for keyword in keywords:
                search_url = f"https://www.sudouest.fr/render/search/all?from_date=&order=&page=1&page_size={str(nb_publications)}&query={keyword}&sort=&to_date="
                yield from self.fetch_and_yield_articles(search_url, nb_publications, since)
        else:
            # Cas sans villes ni mots-clés : utiliser la page d'accueil
            search_url = self.base_url
            yield from self.fetch_and_yield_articles(search_url, nb_publications, since)



    def clean_text(self, text: str) -> str:
        if text:
            return text.replace('\xa0', ' ').strip()
        return 'N/A'
        

    def parse_date(self, date_str: str)-> str:
            # Expression régulière pour capturer la date et l'heure
            match = re.search(r"(\d{2})/(\d{2})/(\d{4}) à (\d+)h(\d+)", date_str)

            if match:
                jour, mois, annee, heure, minute = match.groups()
                
                # Reformater la date en AAAA/MM/JJ HH:MM
                resultat = f"{annee}/{mois}/{jour} {heure}:{minute}"
                return resultat
        



