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
import pickle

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



def test(img_path):

    
    img = cv2.imdecode(np.fromfile(img_path, dtype=np.uint8), cv2.IMREAD_COLOR)


    # img = cv2.imdecode(np.fromfile(img_path, dtype=np.uint8), cv2.IMREAD_COLOR)
    new_path = img_path.replace("data_crop2", "out3")
    print(new_path)
    os.makedirs(os.path.dirname(new_path), exist_ok=True)
    # img[img<20] = 0
    # bg_mask = (img.mean(-1)>20)

    # red_mask = (img[:,:,2]>80)
    red_mask = (img[:,:,0]>80) #blue

    green_mask = (img[:,:,1]>80)


    # overlap = img.copy()
    
    overlap = img.copy()

    overlap[~(red_mask&green_mask)] = 0

    img_green = np.stack([np.zeros_like(img[:,:,1]), green_mask*img[:,:,1], np.zeros_like(img[:,:,1])], axis=-1)
    img_red = np.stack([red_mask*img[:,:,0], np.zeros_like(img[:,:,0]), np.zeros_like(img[:,:,0])], axis=-1)


###########################################################################################
###########################################################################################
    plt.figure(figsize=(20,25))
    grid = plt.GridSpec(6, 1, wspace=0.1, hspace=0.2)
    plt.subplot(grid[0, 0])
    plt.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), aspect='auto')

    
    # plt.show()

###########################################################################################
###########################################################################################
    y, x  = np.nonzero(green_mask)
    df_green = pd.DataFrame({"x": x, "y": y, "group": [t//15 for t in x], "label": ["green" for t in x]})
    y, x  = np.nonzero(red_mask)
    df_red = pd.DataFrame({"x": x, "y": y, "group": [t//15 for t in x], "label": ["red" for t in x]})

    
###########################################################################################
###########################################################################################
    
    
    
    plt.subplot(grid[1, 0])
    plt.imshow(cv2.cvtColor(img_red, cv2.COLOR_BGR2RGB), aspect='auto')

    plt.subplot(grid[2, 0])
    plt.imshow(img_green, aspect='auto')
    
    plt.subplot(grid[3, 0])

    df = pd.concat([df_red, df_green], axis=0)
    


    ax = sns.boxplot(data=df, x='group', y='y', hue= "label", palette={"red":"red", "green": "green"}, boxprops=dict(alpha=0.5))
    plt.gca().invert_yaxis()
    ax.xaxis.set_visible(False)

    ax = plt.subplot(grid[4, 0])
    mean_values_green = df_green.groupby('group')['y'].mean()
    mean_values_red = df_red.groupby('group')['y'].mean()
    
    # print(mean_values_green.to_list())
    # print(mean_values_red.to_list())


    diff = (mean_values_green-mean_values_red).fillna(method='ffill').fillna(method='bfill').to_list()

    diff  = [abs(x) for x in diff]
    diff = sorted(diff)

    sns.barplot(mean_values_green-mean_values_red)


    plt.title("green-red")
    ax.xaxis.set_visible(False)
    # plt.show()
    print('{}_calculate_dis.png'.format(new_path[:-4]))

    ax = plt.subplot(grid[5, 0])
    plt.imshow(cv2.cvtColor(overlap, cv2.COLOR_BGR2RGB), aspect='auto')
    
    # ax.set_aspect('equal', adjustable='box')
    
    # sns.lineplot(diff)

    plt.savefig('{}_calculate_dis.png'.format(new_path[:-4]))



    # plt.show()
    # plt.close()
    # print(diff)

    with open('{}_data.json'.format(new_path[:-4]), 'w') as f:
        json.dump(diff, f)

    with open('{}_green.json'.format(new_path[:-4]), 'w') as f:
        json.dump(sorted(list(mean_values_green)), f)


    with open('{}_red.json'.format(new_path[:-4]), 'w') as f:
        json.dump(sorted(list(mean_values_red)), f)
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

    directory = r"D:\Desktop\measure\data12330\H2AX"
    for root, dirs, files in os.walk(directory):
        for file in files:
            # 检查文件扩展名
            if file.endswith('.jpg'):
                # json_files.append(os.path.join(root, file))

                test(os.path.join(root, file))

    # test(r"D:\Desktop\measure\data_crop\CtBP2绿-PSD95红\M83\m83-11\m83-11-2-distance.png")