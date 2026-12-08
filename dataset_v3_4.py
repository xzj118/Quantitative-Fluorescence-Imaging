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

from scipy import stats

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
                    img_id = file[:8]
                    all_data[group+'_'+img_id] = read_json(os.path.join(root, file))
    
    # all_data = pd.DataFrame(all_data)
    # ax.set_aspect('equal', adjustable='box')
    # fig, ax = plt.subplot()
    list_lens = []
    for k,v in all_data.items():
        # sns.lineplot(v, label=k)
        # print(v)
        list_lens.append(len(v))
    num = min(list_lens)

    data = pd.DataFrame({
        'x': np.tile(range(num), len(all_data)),
        'y': np.concatenate([t[:num] for t in all_data.values()]),
        'group': np.repeat([t.split('_')[1] for t in all_data.keys()], num),
        'group_c': np.repeat([t.split('_')[0] for t in all_data.keys()], num),
    })


    print(data)
    # ax.set_aspect('equal', adjustable='box')
    # sns.lineplot(data=data, x='x', y='y', hue='group', palette='Set1', estimator='mean', ci='sd')
    # plt.legend(title=None)
    # # sns.lineplot(all_data)
    # # plt.show()
    # plt.savefig(os.path.join(path, "fig1.svg"))
    # plt.close()
#######################################################################################################
    sns.violinplot(data=data, x='group_c', y='y', hue='group_c')
    

    groups = data['group_c'].unique()
    p_values = {}
    print(len(groups))
    # 计算组之间的显著性差异
    for i in range(len(groups)):
        for j in range(i + 1, len(groups)):
            group1 = data[data['group_c'] == groups[i]]['y']
            group2 = data[data['group_c'] == groups[j]]['y']
            print(group1)
            stat, p = stats.ttest_ind(group1, group2)
            p_values[(groups[i], groups[j])] = p


    def add_p_value(p_value, x1, x2, y, ax):
    # 格式化 p 值
        p_text = f"p = {p_value:.3f}"
        ax.text((x1 + x2) / 2, y, p_text, ha='center', va='bottom', fontsize=10)

    # 确定标注位置
    y_max = data['y'].max() + 2  # 标注位置在最大值之上
    print(p_values)
    # 根据 p 值添加标注
    for (group1, group2), p in p_values.items():
        add_p_value(p, np.where(groups == group1)[0][0], np.where(groups == group2)[0][0], y_max, plt.gca())


    # 设置标题和标签
    # plt.title('Boxplot with Significance Annotations')
    plt.xlabel('Group')
    plt.ylabel('Values(%)')

    # 显示图形
    plt.tight_layout()
    # plt.show()



    # sns.lineplot(all_data)
    # plt.show()
    plt.savefig(os.path.join(path, "fig5.svg"))
    plt.close()

    with pd.ExcelWriter(os.path.join(path, "fig5.xlsx")) as writer:
    # pd.DataFrame().to_excel(writer, sheet_name='空工作表', index=False)
        for city, group in data.groupby('group_c'):
            group_to_save = group.drop(columns=['group_c'])
            group_to_save.to_excel(writer, sheet_name=city, index=False)
        # data.to_excel(os.path.join(path, "fig4.xlsx"), index=False)
        # test(r"D:\Desktop\measure\data\CtBP2绿-Homer1红\M83-11\M83-11-1-distance.json")
        p_value_df = pd.DataFrame({'p-value': p_values})
        p_value_df.to_excel(writer, sheet_name='p-value', index=False)
        # test(r"D:\Desktop\measure\data\CtBP2绿-Homer1红\M83-11\M83-11-1-distance.json")


if __name__=="__main__":
    root = r"D:\Desktop\measure\data12330\H2AX"
    for name in os.listdir(root):
        main(os.path.join(root, name))
