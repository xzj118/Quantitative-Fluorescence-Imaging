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

def read_json(json_path):
    
    
    # image_path = os.path.join(os.path.dirname(json_path), data.imagePath)
    
    # img = cv2.imdecode(np.fromfile(image_path, dtype=np.uint8), cv2.IMREAD_COLOR)
    # with open(json_path, 'rb') as f:
    #         data = pickle.load(f)

    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data



def main(path):
    # path = r"D:\Desktop\measure\out1\asyn绿-SNAP25红"
    all_data = {}
    
    for group in os.listdir(path):
        directory = os.path.join(path, group)
        for root, dirs, files in os.walk(directory):
            for file in files:
                # 检查文件扩展名
                if file.endswith('_data.json'):
                    # json_files.append(os.path.join(root, file))
                    img_id = file[:-10]
                    print(img_id)
                    print(file)

                    print("*"*50)
                    all_data[group+'_'+img_id] = read_json(os.path.join(root, file))
    
    # all_data = pd.DataFrame(all_data)
    # ax.set_aspect('equal', adjustable='box')
    # fig, ax = plt.subplot()
    list_lens = []
    for k,v in all_data.items():
        # sns.lineplot(v, label=k)
        list_lens.append(len(v))
    num = min(list_lens)
    
    data = pd.DataFrame({
        'x': np.tile(range(num), len(all_data)),
        'y': np.concatenate([t[:num] for t in all_data.values()]),
        'group': np.repeat([t.split('_')[1] for t in all_data.keys()], num),
        'group_c': np.repeat([t.split('_')[0] for t in all_data.keys()], num),

    })
    # ax.set_aspect('equal', adjustable='box')
    sns.lineplot(data=data, x='x', y='y', hue='group_c', palette='Set1', estimator='mean', ci='sd')
    
    plt.legend(title=None)
    # sns.lineplot(all_data)
    # plt.show()
    plt.savefig(os.path.join(path, "fig1.svg"))
    plt.close()
    with pd.ExcelWriter(os.path.join(path, 'fig1-3.xlsx')) as writer:
        # pd.DataFrame().to_excel(writer, sheet_name='空工作表', index=False)
        for city, group in data.groupby('group_c'):
            group_to_save = group.drop(columns=['group_c'])
            group_to_save.to_excel(writer, sheet_name=city, index=False)
    # data.to_excel(os.path.join(path, 'fig1-3.xlsx'), index=False)
#######################################################################################################
    # summary = data.groupby('group')['y'].agg(['mean', 'std']).reset_index()
    # print(summary)

    sns.barplot(data=data, hue='group_c', y='y', ci='sd')
    plt.legend(title=None)
    # sns.lineplot(all_data)
    # plt.show()
    plt.savefig(os.path.join(path, "fig2.svg"))
    plt.close()

    plt.figure(figsize=(20,5))
    sns.boxplot(data=data, x = "group", hue='group_c', y='y')
    plt.legend(title=None)
    # sns.lineplot(all_data)
    # plt.show()
    plt.savefig(os.path.join(path, "fig3.svg"))
    plt.close()
    # test(r"D:\Desktop\measure\data\CtBP2绿-Homer1红\M83-11\M83-11-1-distance.json")


if __name__=="__main__":
    root = r"D:\Desktop\measure\data12330\H2AX"
    for name in os.listdir(root):
        main(os.path.join(root, name))
