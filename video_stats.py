import requests
import json
import os
from dotenv import load_dotenv
from datetime import datetime, timezone

load_dotenv(dotenv_path="./.env")


API_KEY = os.getenv("API_KEY")

CHANNEL_HANDLE = "MrBeast"

maxResults = 50

def get_playlist_id():

    try:

        url = f"https://youtube.googleapis.com/youtube/v3/channels?part=contentDetails&forHandle={CHANNEL_HANDLE}&key={API_KEY}"

        response = requests.get(url, timeout=30)
        response.raise_for_status()

        #print(response)

        data = response.json()

        #print(json.dumps(data,indent=4))

        channel_items = data["items"][0]
        channel_playlist_id = channel_items["contentDetails"]["relatedPlaylists"]["uploads"]

        #print(channel_playlist_id)                                                                 # [Uncomment this line to get the playlist_id]

        return channel_playlist_id


    except requests.exceptions.RequestException as e:
        raise e

def get_video_ids(playlistID):

    video_ids = []

    pageToken = None

    base_url = f"https://youtube.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults={maxResults}&playlistId={playlistID}&key={API_KEY}"

    try:

        while True:
            url = base_url

            if pageToken:
                url +=f"&pageToken={pageToken}"

            response = requests.get(url, timeout=30)
            response.raise_for_status()
            data = response.json()

            for item in data.get("items", []):
                video_id = item['contentDetails']['videoId']
                video_ids.append(video_id)

            pageToken = data.get("nextPageToken")

            if not pageToken:
                break

        return video_ids



    except requests.exceptions.RequestException as e:
        raise e



        

def extract_video_data(video_ids):
    
    extracted_data = []


    def batch_list(video_id_list, batch_size):
        for video_id in range(0, len(video_id_list), batch_size):
            yield video_id_list[video_id: video_id + batch_size]                                    # If we say return then the loop will stop in the first iteration

    try:
        for batch in batch_list(video_ids, maxResults):
            video_ids_str = ",".join(batch)

            url = f"https://youtube.googleapis.com/youtube/v3/videos?part=contentDetails&part=snippet&part=statistics&id={video_ids_str}&key={API_KEY}"

            response = requests.get(url, timeout=30)
            response.raise_for_status()
            data = response.json()

            for item in data.get("items",[]):
                video_id = item["id"]
                snippet = item["snippet"]
                contentDetails = item["contentDetails"]
                statistics = item["statistics"]

                video_data = {                                                                      # Created Dictionary in this block. The dictionary and Appending needs to be inside the for loop to get information for all videos else, if outside for loop, gives only for 1st 50 videos.
                    "video_id": video_id,
                    "title": snippet["title"],
                    "publishedAt": snippet["publishedAt"],
                    "duration": contentDetails["duration"],
                    "viewCount": statistics.get("viewCount", None),
                    "likeCount": statistics.get("likeCount", None),
                    "commentCount": statistics.get("commentCount", None),
                }

                extracted_data.append(video_data)

        return extracted_data


    except requests.exceptions.RequestException as e:
        raise e

def save_to_json(extracted_data):
    file_path = f"./Data/Youtube_data_{datetime.today().strftime('%Y-%m-%d_%H-%M-%S')}.json"

    with open(file_path, "w", encoding = "utf-8") as json_output_file:
        json.dump(extracted_data, json_output_file, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    print("get_playlist_id will be executed")
    playlistID = get_playlist_id()
    #print(get_video_ids(playlistID))                                                               # [Uncomment this line to get the video_ids]                      
    video_ids = get_video_ids(playlistID)
    extract_video_data(video_ids)
    #print(extract_video_data(video_ids))                                                           # [Uncomment this line to get the data]
    video_data = extract_video_data(video_ids)
    save_to_json(video_data)

else:
    print("get_playlist_id will not be executed")

