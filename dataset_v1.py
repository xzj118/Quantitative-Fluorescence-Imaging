import os
import json
import numpy as np
from PIL import Image
import labelme
import cv2
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import sys
def export_masks(json_path):
    data = labelme.LabelFile(filename=json_path)
    
    image_path = os.path.join(os.path.dirname(json_path), data.imagePath)
    
    img = cv2.imdecode(np.fromfile(image_path, dtype=np.uint8), cv2.IMREAD_COLOR)


    with open(json_path, 'r', encoding='utf8') as f:
        data = json.load(f)
    box = data['shapes'][0]['points']

    img = img[int(box[0][1]): int(box[1][1]), int(box[0][0]):int(box[1][0]), :]


            


# # 使用示例
# json_folder = r'D:\Desktop\measure\asyn绿-SNAP25红\WT'  # 替换为你的 JSON 文件夹路径
# image_folder = r'D:\Desktop\measure\asyn绿-SNAP25红\WT'  # 替换为你的图片文件夹路径
# output_folder = r'D:\Desktop\measure\out'  # 替换为你希望保存掩码的文件夹路径

# export_masks(json_folder, image_folder, output_folder)



def test(json_path):
    data = labelme.LabelFile(filename=json_path)
    
    img_path = os.path.join(os.path.dirname(json_path), data.imagePath)
    
    img = cv2.imdecode(np.fromfile(img_path, dtype=np.uint8), cv2.IMREAD_COLOR)


    with open(json_path, 'r', encoding='utf8') as f:
        data = json.load(f)
    box = data['shapes'][0]['points']

    img = img[int(box[0][1]): int(box[1][1]), int(box[0][0]):int(box[1][0]), :]
    # img = cv2.imdecode(np.fromfile(img_path, dtype=np.uint8), cv2.IMREAD_COLOR)
    new_path = img_path.replace("d:\Desktop\measure", "d:\Desktop\measure\out")
    os.makedirs(os.path.dirname(new_path), exist_ok=True)
    # img[img<20] = 0
    bg_mask = (img.mean(-1)>20)

    red_mask = (img[:,:,1] < img[:,:,2])*bg_mask
    green_mask = (~red_mask)*bg_mask

    img_green = img.copy()
    img_green[~green_mask] = 0
    img_red = img.copy()
    img_red[~red_mask] = 0


    
    

    y, x  = np.nonzero(green_mask)

    df_green = pd.DataFrame({"x": x, "y": y, "group": [t//15 for t in x], "label": ["green" for t in x]})
    df = df_green

    plt.figure(figsize=(20,25))
    grid = plt.GridSpec(5, 1, wspace=0.1, hspace=0.2)



    # sns.boxplot(data=df, x = 'x', y = 'y')
    plt.subplot(grid[0, 0])
    plt.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), aspect='auto')

    
    # plt.show()

###########################################################################################
###########################################################################################
    y, x  = np.nonzero(red_mask)

    df_red = pd.DataFrame({"x": x, "y": y, "group": [t//15 for t in x], "label": ["red" for t in x]})
    df = df_red
    

###########################################################################################
###########################################################################################
    
    
    
    plt.subplot(grid[1, 0])
    plt.imshow(cv2.cvtColor(img_red, cv2.COLOR_BGR2RGB), aspect='auto')

    plt.subplot(grid[2, 0])
    plt.imshow(img_green, aspect='auto')
    
    plt.subplot(grid[3, 0])
    # plt.figure(figsize=(20,5), facecolor='none')

    df = pd.concat([df_red, df_green], axis=0)
    # sns.boxplot(data=df_green, x='group', y='y', label = 'green', color = "g")
    # sns.boxplot(data=df_red, x='group', y='y', label = 'red', color = "red")
    
    ax = sns.boxplot(data=df, x='group', y='y', hue= "label", palette={"red":"red", "green": "green"}, boxprops=dict(alpha=0.5))
    plt.gca().invert_yaxis()
    ax.xaxis.set_visible(False)
    # plt.show()
    # plt.close()

    ax = plt.subplot(grid[4, 0])
    mean_values_green = df_green.groupby('group')['y'].mean()
    mean_values_red = df_red.groupby('group')['y'].mean()
    sns.barplot(mean_values_green-mean_values_red)
    plt.title("green-red")
    ax.xaxis.set_visible(False)
    # plt.show()
    print('{}_calculate_dis.png'.format(new_path[:-4]))
    plt.savefig('{}_calculate_dis.png'.format(new_path[:-4]))
    plt.close()
    
    


    # sns.boxplot(data=df, x = 'x', y = 'y')
    # sns.lineplot(data=df, x='x', y='y', ci='sd', label = 'red') 

    # y_red, x  = np.nonzero(red_mask)
    # y_green, x  = np.nonzero(green_mask)


    # df = pd.DataFrame({"x": ["Green"]*len(y_green)+["Red"]*len(y_red), "y": list(y_green)+list(y_red)})
    # plt.figure(figsize=(20,5))
    # sns.boxplot(data=df, x = 'x', y = 'y')

    # # sns.lineplot(data=df, x='x', y='y', ci='sd') 
    # plt.show()

    
    
if __name__=="__main__":

    directory = sys.path[0]
    for root, dirs, files in os.walk(directory):
        for file in files:
            # 检查文件扩展名
            if file.endswith('.json'):
                # json_files.append(os.path.join(root, file))

                test(os.path.join(root, file))