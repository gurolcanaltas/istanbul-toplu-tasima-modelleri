exec(open(LIB).read())
need={'Livery_Yellow':'FFD800','Frame_Black':'101113','Roof_Ivory':'F2F2EE','Interior_Wall':'74777B','Interior_Floor':'3A3D42','Interior_Ceiling':'A9ABAD','Seat_Fabric':'2E3B55','Seat_Shell':'2A2C30','Pole_Yellow':'E9B400','Door_Frame':'1B1D20','Grey_Trim':'8E9296','Lamp_Chrome':'E2E4E6','Lamp_White':'FFF6DF','Lamp_Red':'C40E0E','Lamp_Amber':'F07A10','Plate_White':'EDEEEE','Bus_Cut':'1B1C1E','Led_Board':'08090A','Plate':'0E1114'}
for k,v in need.items():
    if k not in bpy.data.materials: get_mat(k,color=srgb(v))
