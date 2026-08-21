clc;clear all;close;
format shortG
x1 = 17;
x2 = 15;
y1 = 29;
y2 = 0;

XC = round(1000*(x1*0.025+x2*0.001));
YC = round(1000*(y1*0.025+y2*0.001));

FOV10x = 50;

disp(['XC = ',num2str(XC),"milli-inches"])
disp(['YC = ',num2str(YC),"milli-inches"])


CoordMat{1,1} = [floor((XC-FOV10x)/25),floor(mod((XC-FOV10x),25)),floor((YC-FOV10x)/25),floor(mod((YC-FOV10x),25))];
CoordMat{1,2} = [floor(XC/25),floor(mod(XC,25)),floor((YC-FOV10x)/25),floor(mod((YC-FOV10x),25))];
CoordMat{1,3} = [floor((XC+FOV10x)/25),floor(mod((XC-FOV10x),25)),floor((YC-FOV10x)/25),floor(mod((YC-FOV10x),25))];

CoordMat{2,1} = [floor((XC-FOV10x)/25),floor(mod((XC-FOV10x),25)),floor(YC/25),mod(YC,25)];
CoordMat{2,2} = [floor(XC/25),floor(mod(XC,25)),floor(YC/25),mod(YC,25)];
CoordMat{2,3} = [floor((XC+FOV10x)/25),floor(mod((XC-FOV10x),25)),floor(YC/25),mod(YC,25)];


disp(CoordMat)