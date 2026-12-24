
import os
import numpy as np
import tensorflow as tf
from tensorflow.keras.utils import to_categorical
from sklearn.model_selection import train_test_split
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Flatten
from keras.models import load_model
import cv2
import matplotlib.pyplot as plt
from set_image  import square_image, edge_image, resize_image



data_augmentation=tf.keras.Sequential([
    tf.keras.layers.RandomFlip("horizontal_and_vertical"),
    tf.keras.layers.RandomRotation(0.01),
    tf.keras.layers.RandomZoom(0.01),    
    ]    
    )



def aug_img_function(img, y, setname) :
    
    global imgs_train, imgs_train_y
    global imgs_test, imgs_test_y
    global imgs_val, imgs_val_y
    
    
    img_aug = tf.cast(tf.expand_dims(img, 0), tf.float64)
    auged_img = data_augmentation(img_aug)
    numpy_img = auged_img[0].numpy()
    # print(setname,"==========")
    if setname == 'train':
        imgs_train.append(numpy_img)
        imgs_train_y.append(y)
    elif setname == 'test':
        imgs_test.append(numpy_img)
        imgs_test_y.append(y)
    elif setname == 'val':
        imgs_val.append(numpy_img)
        imgs_val_y.append(y)

# split 일경우 파일 path가 다르다 (set_image에 있는 origin_to_predimage를 수정 하였음)
def split_origin_to_predimage(filename, max_dim=(599,599),
                        resize_dim=(50,50)):
  
    print(filename)
    img = cv2.imread(filename)   # filename origin file
    grayimg = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    squareimg=square_image(grayimg, max_dim)
    edgeimg=edge_image(squareimg)
    grayimg=resize_image(edgeimg, resize_dim)
    #  origin/test/class_1/330f0a96-type_1_18.jpg
    label=filename.split("_")[2]
    
    # predict시에 argmax 이므로 int임
    return grayimg, int(label)

def read_folder(dirname):
    global imgs_train, imgs_train_y
    global imgs_test, imgs_test_y
    global imgs_val, imgs_val_y
    # 폴더내 파일 목록 가지고 오기
    folderlist = os.listdir(dirname)
    for f_folder in folderlist:
        if os.path.isdir(dirname+"/"+f_folder):
            read_folder(dirname+"/"+f_folder)
        else:
            fullname=dirname+"/"+f_folder
            # print(dirname+"/"+f_folder) 
            y_temp = 1 if 'origin.jpg' in fullname else 0
            setname=fullname.split("/")[1] 
            img, y = split_origin_to_predimage(dirname+"/"+f_folder)
            print(dirname+"/"+f_folder, setname, y)
            
            augnum=3
            if y_temp == 1:                
                for i in range(augnum*20*50):
                   aug_img_function(img, y, setname)
            else:
                for i in range(augnum*50):
                  
                   aug_img_function(img, y, setname)


def split_preprocess():
    global x_train,x_test, y_train,y_test, x_val,y_val
   
    x_train=np.array(imgs_train)
    y_train=np.array(imgs_train_y)
    x_test=np.array(imgs_test)
    y_test=np.array(imgs_test_y)
    x_val=np.array(imgs_val)
    y_val=np.array(imgs_val_y) 
    
    shuff_train = np.random.permutation(len(x_train))
    x_train=x_train[shuff_train]
    y_train=y_train[shuff_train]
    shuff_test = np.random.permutation(len(x_test))
    x_test=x_test[shuff_test]
    y_test=y_test[shuff_test]
    
    shuff_val = np.random.permutation(len(x_val))
    x_val=x_val[shuff_val]
    y_val=y_val[shuff_val]
       
    #minmax 정규화 (x-min)/(max-min)
    x_train = x_train/255 
    x_test = x_test/255  
    x_val = x_val/255  
    #레이블을 onehot인코딩하기
    y_train = to_categorical(y_train)
    y_test = to_categorical(y_test)
    y_val = to_categorical(y_val)

# 3-1.model 정의
def set_model(base_shape):    
    global model, history
    #model = tf.keras.models.Sequential()  # import 정의 않함
    model = Sequential()   # model clear setting
    model.add(Flatten(input_shape = base_shape))
    model.add(Dense(64, activation='relu'))
    model.add(Dense(32, activation='relu'))
    model.add(Dense(11, activation='softmax'))  #multi classfication
    #  softmax multi classfication
    model.compile(optimizer='adam', 
                  loss='categorical_crossentropy',metrics=['acc'])
    # 3_2 : 학습    
    history = model.fit(x_train,y_train, epochs=30,
            batch_size=50, validation_data=(x_val,y_val))      
    



def get_evaluation():
    model.evaluate(x_test,y_test)
    #평가하기
    #혼동행렬 출력하기
    results = model.predict(x_test)
    from sklearn.metrics import confusion_matrix
    cm=confusion_matrix(np.argmax(y_test,axis=-1),\
                        np.argmax(results,axis=-1))
    cm    
    #혼동행렬을 heatmap으로 출력하기
    import seaborn as sns
    plt.figure(figsize = (7, 7))
    sns.heatmap(cm, annot = True, fmt = 'd',cmap = 'Blues')
    plt.xlabel('예측 label', fontsize = 15)
    plt.ylabel('이미지 label', fontsize = 15)
    plt.show()

def get_prediction(folder_path):
 
    file_list = os.listdir(folder_path)
    count=0    
    for file_name in file_list:
        img = cv2.imread(file_name)   # file_name test  file       
        x,y=split_origin_to_predimage(folder_path+"/"+file_name)
        x=x.reshape(1, 50,50)
        results = model.predict(x)
        result=np.argmax(results,axis=-1)
        if result == y : count +=1
    
    print(count/len(file_list)*100,"%")

    
   

'''

'''

####  read_folder가 재귀 함수(recursive) 여서 초기화를 꼭 해야 한다
imgs_train=[]  # image numpy
imgs_train_y=[]  # 지도학습 -- 우량, 분량 
imgs_test=[]  # image numpy
imgs_test_y=[]  # 지도학습 -- 우량, 분량 
imgs_val=[]  # image numpy
imgs_val_y=[]  # 지도학습 -- 우량, 분량             

#1. 분리된(train, test, val) 이미지를  np data 으로 만든다
read_folder('origin')   
#2. np data 전처리
split_preprocess()
#3. model 완성
set_model((50,50))
#4. 평가
get_evaluation()  #별도의 파일로 만들어진 x_test를 이용한다


# 하위 디렉토리 허용 않됨
# 파일에 접근하는 방법을 수정 하여야 한다
get_prediction('test')