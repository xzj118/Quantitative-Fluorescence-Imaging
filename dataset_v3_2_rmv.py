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
    # print(new_path)
    os.makedirs(os.path.dirname(new_path), exist_ok=True)
    # img[img<20] = 0
    # bg_mask = (img.mean(-1)>20)

    red_mask = (img[:,:,0]>80)
    green_mask = (img[:,:,1]>80)


    # overlap = img.copy()
    
    # overlap = img.copy()

    overlap_mask = np.bitwise_and(red_mask,green_mask)

    union_mask = np.bitwise_or(red_mask,green_mask)

    # overlap_mask = (overlap.mean(-1)>0)
    # print(overlap.shape)
    # print(overlap_mask.shape)
    gap = 15
   
    y, x  = np.nonzero(green_mask)
    df_green = pd.DataFrame({"x": x, "y": y, "count": [1 for i in x], "group": [t//gap for t in x]})
    y, x  = np.nonzero(red_mask)
    df_red = pd.DataFrame({"x": x, "y": y, "count": [1 for i in x], "group": [t//gap for t in x]})
    y, x  = np.nonzero(overlap_mask)
    df_overlap = pd.DataFrame({"x": x, "y": y, "count": [1 for i in x], "group": [t//gap for t in x]})
    y, x  = np.nonzero(union_mask)
    df_union = pd.DataFrame({"x": x, "y": y, "count": [1 for i in x], "group": [t//gap for t in x]})


    mean_values_green = np.array(df_green.groupby('group')['count'].sum())
    mean_values_red = np.array(df_red.groupby('group')['count'].sum())

    mean_values_overlap = np.array(df_overlap.groupby('group')['count'].sum())
    mean_values_union = np.array(df_union.groupby('group')['count'].sum())

    
    # print(mean_values_red)
    # print(mean_values_green)
    # print(mean_values_red[0].shape)

    n = min([len(mean_values_red), len(mean_values_green), len(mean_values_overlap), len(mean_values_union)])
    # print("adadsadsadsadsad")
    # print(n)
    mean_values_green = mean_values_green[:n]
    mean_values_red = mean_values_red[:n]
    mean_values_overlap = mean_values_overlap[:n]
    mean_values_union = mean_values_union[:n]

    rates = (np.array(mean_values_overlap))/(np.array(mean_values_green)+np.array(mean_values_red)-np.array(mean_values_overlap))*100

    rates = (np.array(mean_values_overlap))/(np.array(mean_values_union))*100

    # print(np.array(mean_values_green))
    # print(np.array(mean_values_red))
    # print(np.array(mean_values_overlap))
    # print(rates)
    
    if np.any(rates>100):
        indices_greater_than_100 = np.where(rates > 100)[0]
        rates[indices_greater_than_100] = 100
    if np.any(rates<0):
        indices_less_than_100 = np.where(rates < 0)[0]
        rates[indices_less_than_100] = 0

        # print("-"*50)
        # print(np.array(mean_values_green))
        # print(np.array(mean_values_red))
        # print(np.array(mean_values_overlap))
        # print(np.array(mean_values_union))
        # print(rates)
        # print(mean_values_green+mean_values_red-mean_values_overlap-mean_values_union)

        # print(overlap_mask.sum()/(red_mask.sum(0)+green_mask.sum(0)))
        # print(indices_greater_than_100)
        # print(mean_values_overlap)
        # print(mean_values_green)
        # print(mean_values_red)


        print(new_path)
    # print(rates)

    
# ###########################################################################################
# ###########################################################################################
    
    
    
#     plt.subplot(grid[1, 0])
#     plt.imshow(cv2.cvtColor(img_red, cv2.COLOR_BGR2RGB), aspect='auto')

#     plt.subplot(grid[2, 0])
#     plt.imshow(img_green, aspect='auto')
    
#     plt.subplot(grid[3, 0])

#     df = pd.concat([df_red, df_green], axis=0)
    


#     ax = sns.boxplot(data=df, x='group', y='y', hue= "label", palette={"red":"red", "green": "green"}, boxprops=dict(alpha=0.5))
#     plt.gca().invert_yaxis()
#     ax.xaxis.set_visible(False)

#     ax = plt.subplot(grid[4, 0])
#     mean_values_green = df_green.groupby('group')['y'].mean()
#     mean_values_red = df_red.groupby('group')['y'].mean()
    
#     diff = (mean_values_green-mean_values_red).to_list()
#     diff = sorted(diff)

#     sns.barplot(mean_values_green-mean_values_red)


#     plt.title("green-red")
#     ax.xaxis.set_visible(False)
#     # plt.show()
#     print('{}_calculate_dis.png'.format(new_path[:-4]))

#     ax = plt.subplot(grid[5, 0])
#     plt.imshow(cv2.cvtColor(overlap, cv2.COLOR_BGR2RGB), aspect='auto')
    
#     # ax.set_aspect('equal', adjustable='box')
    
#     # sns.lineplot(diff)

#     plt.savefig('{}_calculate_dis.png'.format(new_path[:-4]))



#     # plt.show()
#     # plt.close()
    

#     with open('{}_data.json'.format(new_path[:-4]), 'w') as f:
#         json.dump(diff, f)

    with open('{}_overlap_rates.json'.format(new_path[:-4]), 'w') as f:
        json.dump(rates.tolist(), f)


#     with open('{}_red.json'.format(new_path[:-4]), 'w') as f:
#         json.dump(sorted(list(mean_values_red)), f)
#     # sns.boxplot(data=df, x = 'x', y = 'y')
#     # sns.lineplot(data=df, x='x', y='y', ci='sd', label = 'red') 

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
            if file.endswith('.jpg'):
                # json_files.append(os.path.join(root, file))
                
                test(os.path.join(root, file))

    # test(r"D:\Desktop\measure\data\CtBP2绿-Homer1红\M83-11\M83-11-1-distance.json")