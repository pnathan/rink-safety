# name, type, mode, slide, nominal mass g (zero if unknown), test data, source
bike={'Abus PowerDome MIPS':[170,173],'Abus Urban-I 3.0 MIPS':[189,185],'Lazer Codax KinetiCore':[151,154],'Lazer Verde KinetiCore':[168,188],'Limar Alben':[142,132],'POC Cularis':[137,160],'POC Cytal':[120,127],'Scott Argo Plus':[176,186],'Specialized Loma':[186,184],'Sweet Protection Falconer 2Vi MIPS':[135,161],'Sweet Protection Stringer MIPS':[178,166]}
snow={'Bliz Head Cover':204,'Everest Alpine MIPS':212,'Everest Alpine':211,'Giro Nine MIPS':215,'Oakley Mod3 MIPS':193,'POC Obex SPIN':224,'POC Skull Orbic X SPIN':166,'Salomon Cruiser 4D':202,'Scott Quiver Plus MIPS':196,'SHRED U Bumper Noshock RES':241,'Smith Aspect MIPS':204,'Sweet Protection Rambler MIPS':211,'Sweet Protection Volata MIPS':165,'Tecnopro Pulse':214}
records=[]
def add(name,group,kind,slip,mass,test,source,note):
 records.append(dict(name=name,group=group,kind=kind,slip=slip,mass=mass,test=test,source=source,note=note))
for name,vals in bike.items():add(name,'Bike','bike','KinetiCore' not in name,0,vals,'https://www.folksam.se/media/S41586-cykelhjalmstest-2025-vuxen-eng_tcm5-84883.pdf','Folksam 2025 · crown and side, not rear')
for name,val in snow.items():add(name,'Snow','snow','MIPS' in name or 'SPIN' in name,0,[val],'https://www.folksam.se/media/S40056-folksam-ski-helmet-test-report-2019_tcm5-41788.pdf','Folksam 2019 · straight drop, not rear-specific')
for name,slip,test in [('Smith Maze',False,[88,135,6100,8750]),('Smith Maze MIPS',True,[83,130,5400,7050]),('Anon Logan WaveCel',True,[57,96,2050,4350])]:
 add(name,'Snow','oblique',slip,0,test,'https://pmc.ncbi.nlm.nih.gov/articles/PMC8510952/','Rear, 45° oblique. Approximate figure readings. A study author co-invented WaveCel.')
for name,mass,lo,hi in [('Bont short track',260,90.15,170.40),('Skate-Tec 010',293,85.69,147.54),('Louis Garneau Vitesse MIPS',350,105.52,170.50)]:
 add(name,'Speed skate','ram','MIPS' in name,mass,[lo,hi],'https://www.mdpi.com/2673-7078/4/3/34','Rear ram test, not a drop. Higher speed reserved as a check.')
for name,mass,link,note in [
 ('CCM FL500',0,'https://www.helmet.beam.vt.edu/hockey-helmet-ratings.html','Multi-layer liner.'),
 ('Bauer RE-AKT 200',0,'https://www.helmet.beam.vt.edu/hockey-helmet-ratings.html','Suspended multi-density liner.'),
 ('Warrior Krown 360',0,'https://www.hockeyworld.com/WARRIOR-Krown-360-Hockey-Helmet','Segmented shell and mixed foam.'),
 ('Bauer Hyperlite 2',556,'https://www.purehockey.com/product/bauer-hyperlite-2-hockey-helmet/itm/56920-2/','Retailer medium mass.'),
 ('Valor Axiom',0,'https://valorhockey.com/products/axiom/','One-piece shell.')]:
 add(name,'Hockey','hockey',False,mass,[],link,note+' Shared resilient-liner proxy. No rear fit.')
for name,group,slide,mass,link in [
 ('Bell Local','Skate',False,445,'https://www.bellhelmets.com/product/local/100000000600000020.html'),
 ('Triple Eight Gotham MIPS','Skate',True,0,'https://triple8.com/collections/all-products/products/dual-certified-gotham-mips-helmet-black-matte'),
 ('Giro Quarter MIPS','Skate',True,480,'https://www.giro.com/product/quarter-mips-helmet/100000000500000030.html'),
 ('Bern Watts 2.0 MIPS','Skate',True,470,'https://bernhelmets.com/collections/bike/products/summer-watts-2-0'),
 ('Bern Hudson MIPS','E-bike',True,0,'https://bernhelmets.com/collections/bike-helmets/products/hudson'),
 ('Trek Rally WaveCel','Trail',True,0,'https://www.trekbikes.com/gb/en_GB/FAQ/trek-rally-wavecel-mountain-bike-helmet-24/'),
 ('Fox Rampage Pro Carbon Celz MIPS','Downhill',True,1230,'https://www.foxracing.com/product/rampage-pro-carbon-celz-mips-helmet/30163.html'),
 ('Leatt Gravity 4.0','Downhill',True,0,'https://int.leatt.com/collections/mtb/products/helmet-mtb-gravity-4-0-my27')]:
 add(name,group,'spec',slide,mass,[],link,'Architecture proxy only. Verify the exact activity label and size.')
for name,key,note,link in [
 ('Hövding 3 · inflated proxy','bag','Pressure and flat result from pre-inflated test. Unknown bag geometry. Historical cycling device.','https://www.grahamfeest.com/wp-content/uploads/2020/06/bicycle-helmets-testing-Report-2020.pdf'),
 ('120 mm · research envelope','research','Published thickness and pressure. Our own gas law and geometry.','https://pubmed.ncbi.nlm.nih.gov/27679447/'),
 ('Hybrid · full cushion','full','Generic airbag over a crushable helmet. Concept only.','https://www.autoliv.com/press/autoliv-and-poc-join-forces-reduce-cyclist-head-injuries-helmet-integrated-airbag-2035558'),
 ('Hybrid · reduced cushion','partial','Same base with 40% thickness and half pressure. Illustrative failure case.',''),
 ('Hybrid · missed deployment','miss','Same passive base without air assistance.','')]:
 add(name,'Airbag',key,False,0,[40] if key=='bag' else [],link,note)
for name,mass,link in [
 ('Bern Macon 2.0 MIPS Winter',450,'https://bernhelmets.com/products/macon-2-0-mips-winter-helmet'),
 ('Bern Watts 2.0 MIPS Winter',500,'https://bernhelmets.com/collections/snow-helmets/products/watts-2-0-winter-helmet-with-compass-fit?variant=45487336292504'),
 ('Smith Mission MIPS · past season',450,'https://www.smithoptics.com/en-us/products/mission-mips-r-sale?variant=46957644906734'),
 ('Smith Survey MIPS',0,'https://www.smithoptics.com/en-us/collections/helmets/products/survey-mips-r')]:
 add(name,'Bike + snow','spec',True,mass,[],link,'Manufacturer lists snow and CPSC bike certifications. Verify the label on the exact version. No rear calibration.')
for thick in (40,60,80):
 add(str(thick)+' mm · single-use foam concept','Concept','crush',True,0,[], '', 'Hypothetical extra stroke. Not an available helmet or a modification plan.')
for name,t in [('Ventete aH-1 R',[70.2,26.5,4000]),('Specialized Align II MIPS',[111.4,23.5,3200]),('Bontrager Solstice',[121.9,31.1,6000]),('Halfords Urban',[162.9,30.3,8160])]:
 add(name,'Pre-inflated' if name.startswith('Ventete') else 'Bike','vent' if name.startswith('Ventete') else 'imperial','MIPS' in name,465 if name.startswith('Ventete') else 0,t,'https://doi.org/10.1038/s41598-025-10615-9','Rear test at 45°, three repeats. Only 4.60 m/s normal. Pitch speed held out.')
