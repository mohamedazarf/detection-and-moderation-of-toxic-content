import logging
import re
from pydantic import BaseModel
from requests_html import HTML, HTMLSession
from typing import Generator, Dict, Any, Optional, Set, Tuple,List
from datetime import datetime, timezone
import time
from typing import List
from uuid import uuid4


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
        comments_full: List[str]

        def to_dict(self):
            return {
                "post_id": self.post_id,
                "author": self.author,
                "title": self.title,
                "description": self.description,
                "contenu": self.contenu,
                "date": self.date,
                "url": self.url,
                "image": self.image,
                "number_of_comments": self.number_of_comments,
                "comments_full": self.comments_full,
            }
class PublicationMixin:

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
            
    def get_article_title(self,article_element):
        return article_element.find("h1", first=True).text

    def get_article_author(self, article_element):
        author_element = article_element.find(".fig-content-metas__authors", first=True)
        return author_element.text.strip() if author_element else "Par Le Figaro avec AFP"


    # def get_article_date(self,article_element):
    #     date_element = article_element.find(".fig-content-metas__pub-maj-date", first=True) \
    #         or article_element.find(".fig-content-metas__pub-date", first=True)
    #     return date_element.find("time", first=True).text if date_element else "date inconnue"
    # def get_article_date(self, article_element):
    #     date_element = article_element.find(".fig-content-metas__pub-maj-date", first=True) \
    #         or article_element.find(".fig-content-metas__pub-date", first=True)

    #     if date_element:
    #         time_element = date_element.find("time", first=True)
    #         if time_element and "datetime" in time_element.attrs:
    #             datetime_str = time_element.attrs["datetime"]
    #             try:
    #                 # Parsing direct du format ISO 8601
    #                 article_datetime = datetime.fromisoformat(datetime_str)
    #                 # Mise à zéro des heures et minutes
    #                 return article_datetime.replace(hour=0, minute=0)
    #             except ValueError as e:
    #                 print(f"[DEBUG] Erreur lors du parsing ISO 8601 : {e}")

    #         # Fallback si le datetime est absent ou incorrect
    #         return time_element.text.strip() if time_element else datetime.today().strftime('%Y-%m-%d')
    #     else:
    #         return datetime.today().strftime('%Y-%m-%d')
    

    def get_article_date(self, article_element) -> datetime:
        try:
            # Essayer différents sélecteurs possibles
            date_element = (
                article_element.find(".fig-content-metas__pub-maj-date", first=True) or
                article_element.find(".fig-content-metas__pub-date", first=True) or
                article_element.find(".firstBroadcastAt", first=True)
            )

            if date_element:
                time_element = date_element.find("time", first=True)
                if time_element and "datetime" in time_element.attrs:
                    datetime_str = time_element.attrs["datetime"]

                    # Corriger les formats ISO sans timezone explicite
                    if datetime_str.endswith("Z"):
                        datetime_str = datetime_str.replace("Z", "+00:00")

                    article_datetime = datetime.fromisoformat(datetime_str)

                    # Optionnel : mettre heure/minute à zéro si tu veux ignorer l'heure exacte
                    return article_datetime.replace(hour=0, minute=0)

        except Exception as e:
            print(f"[DEBUG] Erreur lors de l'extraction/parsing de la date : {e}")

        # Fallback : retour d'une date valide (datetime, pas str !)
        return datetime.now(timezone.utc)


    def get_article_description(self,article_element):
        desc = article_element.find(".fig-standfirst", first=True) or article_element.find(".description", first=True)
        return desc.text if desc else "pas de description"

    def get_article_content(self,article_element):
        paragraphs = article_element.find("p.fig-paragraph")
        return "".join(p.text for p in paragraphs).replace('\xa0', ' ') if paragraphs else "pas de contenu"

    def get_article_images(self,article_element):
        image = article_element.find("div.fig-media__container > img.fig-media-photo", first=True)

        image_url = None
        if image:
            srcset = image.attrs.get("data-srcset", "")
            if srcset:
                image_url = srcset.split()[0]

        # Toujours utiliser une liste (vide ou avec une URL)
        image_list = [image_url] if image_url else []
        return image_list

        # images = article_element.find("img")
        # return [img.attrs.get("src") for img in images if img.attrs.get("src")]

    def get_number_of_comments(self,article):
        comment_title = article.find(".fig-comments__title", first=True)
        if not comment_title:
            return 0
        text = comment_title.text.strip()
        return int("".join(filter(str.isdigit, text))) if text.lower() not in ("aucun commentaire", "pas de commentaire") else 0

    def get_comments(self,article):
        comments_list = article.find(".fig-comments__list", first=True)
        if not comments_list:
            return []
        items = comments_list.find(".fig-comments__item")
        return [item.find(".fig-comment__text", first=True).text for item in items]

    # def get_articles_data(url: str) -> List[Pubs]:
    #     articles_data = []

    #     page = driver.load_page(url)
    #     urls = page.find(".fig-profil-headline a")
    #     hrefs = [url.attrs['href'] for url in urls]

    #     for href in hrefs:
    #         article = driver.load_page(href)
    #         article_element = article.find("article", first=True)
    #         if not article_element:
    #             continue

    #         pub = Pubs(
    #             post_id=str(uuid4()),
    #             author=get_article_author(article_element),
    #             title=get_article_title(article_element),
    #             description=get_article_description(article_element),
    #             contenu=get_article_content(article_element),
    #             date=get_article_date(article_element),
    #             url=href,
    #             image=get_article_images(article_element),
    #             number_of_comments=get_number_of_comments(article),
    #             comments_full=get_comments(article)
    #         )

    #         articles_data.append(pub)
    #     return articles_data



    def fetch_and_yield_articles(self,
        search_url: str,
        nb_publications: int = 25,
        since: Optional[str] = None
    ) -> Generator[Pubs, None, None]:
        i=0
        since_datetime = None
        if since:
            since_datetime = datetime.strptime(since, "%Y-%m-%d %H:%M")

        page = self.load_page(search_url)
        urls = page.find(".fig-profil-headline a")
        hrefs = [url.attrs['href'] for url in urls if url.attrs.get("href")]

        print(f"[DEBUG] Nombre d'articles extraits: {len(hrefs)}")
        seen_posts = set()
        collected = 0

        for href in hrefs:
            if collected >= nb_publications:
                break
            try:
                article = self.load_page(href)
                if article is not None:
                    article_element = article.find("article", first=True)
                else:
                    logging.error("L'article est None.")

                if not article_element:
                    print(f"[DEBUG] Aucun élément <article> trouvé pour {href}")
                    continue

                article_datetime = self.get_article_date(article_element)
                since_datetime = None
                # if since:
                #     since_datetime = datetime.strptime(since, "%Y-%m-%d %H:%M")

                # if article_datetime.tzinfo is not None and since_datetime.tzinfo is None:
                #     since_datetime = since_datetime.replace(tzinfo=article_datetime.tzinfo)

                #     if article_datetime <= since_datetime:
                #         print(f"[DEBUG] Article ignoré (trop ancien): {article_datetime}")
                #         continue
                if since:
                    since_datetime = datetime.strptime(since, "%Y-%m-%d %H:%M")

                # ...

                article_datetime = self.get_article_date(article_element)

                if since_datetime and article_datetime:
                    if article_datetime.tzinfo and not since_datetime.tzinfo:
                        since_datetime = since_datetime.replace(tzinfo=article_datetime.tzinfo)

                    if article_datetime <= since_datetime:
                        print(f"[DEBUG] Article ignoré (trop ancien): {article_datetime}")
                        continue


                post_id = str(uuid4())
                title = self.get_article_title(article_element)
                identifier = (post_id, title)

                if identifier in seen_posts:
                    print(f"[DEBUG] Doublon ignoré: {title}")
                    continue

                seen_posts.add(identifier)

                pub = Pubs(
                    post_id=post_id,
                    author=self.get_article_author(article_element),
                    title=title,
                    description=self.get_article_description(article_element),
                    contenu=self.get_article_content(article_element),
                    date=str(article_datetime),
                    url=href,
                    image=self.get_article_images(article_element),
                    number_of_comments=self.get_number_of_comments(article),
                    comments_full=self.get_comments(article)
                )
                i+=1
                print(f"[DEBUG] Article accepté et yieldé: {title}")
                print(f"*************{i}**************")
                yield pub.to_dict()
                collected += 1

            except Exception as e:
                print(f"[DEBUG] Erreur lors du traitement de l'article {href}: {e}")
                continue











    # from typing import Optional
    # from requests_html import HTML, HTMLSession
    # from leFigaro_driver.drivers import SudOuestDriver

    # driver=SudOuestDriver()
    # page = driver.load_page("https://recherche.lefigaro.fr/recherche/tunisie/")
    # urls=page.find(".fig-profil-headline a")
    # hrefs = [url.attrs['href'] for url in urls]


    # # Afficher les liens
    # for href in hrefs:
    #     # print(href)
    #     article=driver.load_page(href)
    #     article_element=article.find("article",first=True)
    #     article_title=article_element.find("h1",first=True).text
    #     article_author=article_element.find(".fig-content-metas__authors",first=True).text
    #     article_date=article_element.find(".fig-content-metas__pub-maj-date",first=True).find("time",first=True).text if article_element.find(".fig-content-metas__pub-maj-date",first=True) else article_element.find(".fig-content-metas__pub-date",first=True).find("time",first=True).text
    #     article_description=article_element.find(".fig-standfirst",first=True).text if article_element.find(".fig-standfirst",first=True) else "pas de description"
    #     article_paragraphs=article_element.find("p.fig-paragraph")
    #     article_content=""
    #     for article_paragraph in article_paragraphs:
    #        article_content+=article_paragraph.text
    #     article_content=article_content.replace('\xa0', ' ')
    #     comments_element = article.find(".fig-comments__title", first=True)
    #     if comments_element:
    #         comments_text = comments_element.text.strip()
    #         if comments_text.lower() in ("aucun commentaire", "pas de commentaire"):
    #             article_number_of_comments = 0
    #         else:
    #             # Extraction du nombre (supprime tous les caractères non numériques)
    #             article_number_of_comments = int("".join(filter(str.isdigit, comments_text)))
    #     else:
    #         article_number_of_comments = 0
    #     comments=[]
    #     comments_list = article.find(".fig-comments__list", first=True)
    #     if comments_list:
    #         # Trouver tous les <li> contenant les commentaires
    #         comments_items = comments_list.find(".fig-comments__item")
    #         for item in comments_items:
    #             text_elem = item.find(".fig-comment__text", first=True)
    #             comments.append(text_elem.text)

    #    # Trouver la liste des commentaires (le <ul>)
    #     print("lien: ",href)
    #     print(article_title)
    #     print(article_author)
    #     print(article_date)
    #     print(article_content)
    #     print(article_number_of_comments)
    #     print("------les commentaires--------")
    #     print(comments)


    # # # # Initialiser une liste pour stocker les commentaires
    # # # comments_data = []
    # # # comments_list=[]
    # # # if comments_list:
    # # #     # Trouver tous les <li> contenant les commentaires
    # # #     comments_items = comments_list.find(".fig-comments__item")
        
    # # #     for item in comments_items:
    # # #         # username_elem = item.find(".fig-comment__username", first=True)
    # # #         # date_elem = item.find(".fig-comment__date time", first=True)
    # # #         text_elem = item.find(".fig-comment__text", first=True)

    # # #         # username = username_elem.text if username_elem else None
    # # #         # date = date_elem.attrs["datetime"] if date_elem else None
    # # #         text = text_elem.text if text_elem else None

    # # #         # comments_data.append({
    # # #         #     "username": username,
    # # #         #     "date": date,
    # # #         #     "text": text
    # # #         # })
    # # #         comments_list.append(text)
