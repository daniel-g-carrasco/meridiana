"""Frozen IFC4 pair and analytical hits in metres, relative to the first footprint at ground."""
PAIR = ("""ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('ViewDefinition [DesignTransferView]'),'2;1');
FILE_NAME('sample.ifc','2026-01-01T00:00:00',(''),(''),'','','');
FILE_SCHEMA(('IFC4'));
ENDSEC;
DATA;
#1=IFCCARTESIANPOINT((0.,0.,0.));
#2=IFCAXIS2PLACEMENT3D(#1,$,$);
#3=IFCGEOMETRICREPRESENTATIONCONTEXT($,'Model',3,1.E-5,#2,$);
#4=IFCSIUNIT(*,.LENGTHUNIT.,$,.METRE.);
#5=IFCUNITASSIGNMENT((#4));
#6=IFCPROJECT('0PrismaSynthetic000002',$,'Synthetic',$,$,$,$,(#3),#5);
#10=IFCRECTANGLEPROFILEDEF(.AREA.,$,$,4.,4.);
#11=IFCDIRECTION((0.,0.,1.));
#12=IFCEXTRUDEDAREASOLID(#10,#2,#11,2.);
#13=IFCSHAPEREPRESENTATION(#3,'Body','SweptSolid',(#12));
#14=IFCPRODUCTDEFINITIONSHAPE($,$,(#13));
#8=IFCCARTESIANPOINT((800000.0,0.0,90.0));
#9=IFCAXIS2PLACEMENT3D(#8,$,$);
#15=IFCLOCALPLACEMENT($,#9);
#16=IFCBUILDINGELEMENTPROXY('0PrismaSynthetic000001',$,'Inspection block','Synthetic object',$,#15,#14,'DEMO',.NOTDEFINED.);
#17=IFCPROPERTYSINGLEVALUE('Finish',$,IFCLABEL('Gloss'),$);
#18=IFCPROPERTYSET('0PrismaSynthetic000003',$,'Sample', $,(#17));
#19=IFCRELDEFINESBYPROPERTIES('0PrismaSynthetic000004',$,$,$,(#16),#18);
#20=IFCCOLOURRGB($,0.78,0.28,0.11);
#21=IFCSURFACESTYLERENDERING(#20,0.0,$,$,$,$,$,$,.NOTDEFINED.);
#22=IFCSURFACESTYLE($,.BOTH.,(#21));
#23=IFCSTYLEDITEM(#12,(#22),$);
ENDSEC;
END-ISO-10303-21;
""", """ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('ViewDefinition [DesignTransferView]'),'2;1');
FILE_NAME('sample.ifc','2026-01-01T00:00:00',(''),(''),'','','');
FILE_SCHEMA(('IFC4'));
ENDSEC;
DATA;
#1=IFCCARTESIANPOINT((0.,0.,0.));
#2=IFCAXIS2PLACEMENT3D(#1,$,$);
#3=IFCGEOMETRICREPRESENTATIONCONTEXT($,'Model',3,1.E-5,#2,$);
#4=IFCSIUNIT(*,.LENGTHUNIT.,$,.METRE.);
#5=IFCUNITASSIGNMENT((#4));
#6=IFCPROJECT('0PrismaSynthetic000002',$,'Synthetic',$,$,$,$,(#3),#5);
#10=IFCRECTANGLEPROFILEDEF(.AREA.,$,$,4.,4.);
#11=IFCDIRECTION((0.,0.,1.));
#12=IFCEXTRUDEDAREASOLID(#10,#2,#11,2.);
#13=IFCSHAPEREPRESENTATION(#3,'Body','SweptSolid',(#12));
#14=IFCPRODUCTDEFINITIONSHAPE($,$,(#13));
#8=IFCCARTESIANPOINT((800006.0,0.0,91.0));
#7=IFCDIRECTION((0.8,0.6,0.));
#9=IFCAXIS2PLACEMENT3D(#8,$,#7);
#15=IFCLOCALPLACEMENT($,#9);
#16=IFCBUILDINGELEMENTPROXY('0PrismaSynthetic000001',$,'Inspection block','Synthetic object',$,#15,#14,'DEMO',.NOTDEFINED.);
#17=IFCPROPERTYSINGLEVALUE('Finish',$,IFCLABEL('Gloss'),$);
#18=IFCPROPERTYSET('0PrismaSynthetic000003',$,'Sample', $,(#17));
#19=IFCRELDEFINESBYPROPERTIES('0PrismaSynthetic000004',$,$,$,(#16),#18);
#20=IFCCOLOURRGB($,0.11,0.58,0.86);
#21=IFCSURFACESTYLERENDERING(#20,0.5,$,$,$,$,$,$,.NOTDEFINED.);
#22=IFCSURFACESTYLE($,.BOTH.,(#21));
#23=IFCSTYLEDITEM(#12,(#22),$);
ENDSEC;
END-ISO-10303-21;
""")
# Origin, direction, nearest layer and point. Both layers deliberately use #16 and the same GUID.
RAYS = (
    ([0, 8, 0], [0, -1, 0], 0, [0, 2, 0]),
    ([6, 8, 0], [0, -1, 0], 1, [6, 3, 0]),
    ([12, 1.5, 0], [-1, 0, 0], 1, [8.5, 1.5, 0]),
    ([-5, 1, 0], [1, 0, 0], 0, [-2, 1, 0]),
    ([6, 2, -8], [0, 0, 1], 1, [6, 2, -2.5]),
    ([3, 8, 0], [0, -1, 0], None, None),
)
# Ray index, axis, high limit, remaining layer and point after clipping.
CUTS = (
    (0, 1, 1.999, 0, [0, 0, 0]),
    (2, 0, 4, 1, [3.5, 1.5, 0]),
    (2, 0, 3, 0, [2, 1.5, 0]),
)
