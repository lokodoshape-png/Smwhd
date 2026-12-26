file(READ ${IN} D HEX)
string(REGEX REPLACE "([0-9a-f][0-9a-f])" "0x\\1," D "${D}")
file(WRITE ${OUT} "extern const unsigned char ${NAME}[]; extern const unsigned ${NAME}_size;\nconst unsigned char ${NAME}[]={${D}};\nconst unsigned ${NAME}_size=sizeof(${NAME});\n")
