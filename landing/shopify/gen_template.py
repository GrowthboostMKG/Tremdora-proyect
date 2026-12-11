import json
B=lambda s:s
main_blocks={
 "description":{"type":"description","settings":{}},
 "judge_me_reviews_preview_badge":{"type":"shopify://apps/judge-me-reviews/blocks/preview_badge/61ccd3b1-a9f2-4160-9fe9-4fec8413e5d8","settings":{}},
 "title":{"type":"title","settings":{}},
 "icon_with_text_checks":{"type":"icon-with-text","settings":{"layout":"vertical",
   "icon_1":"heart","image_1":"shopify://shop_images/tilde_ok_2.png","heading_1":"<strong>Comprende lo que estás sintiendo</strong>",
   "icon_2":"return","image_2":"shopify://shop_images/tilde_ok_2.png","heading_2":"<strong>Suelta la culpa y el \"y si...\"</strong>",
   "icon_3":"truck","image_3":"shopify://shop_images/tilde_ok_2.png","heading_3":"<strong>Acompaña a los niños y a tus otras mascotas</strong>"}},
 "price":{"type":"price","settings":{}},
 "variant_picker":{"type":"variant_picker","settings":{"picker_type":"button","swatch_shape":"circle"}},
 "buy_buttons":{"type":"buy_buttons","settings":{"show_dynamic_checkout":False,"show_gift_card_recipient":True}},
 "icon_with_text_iconos":{"type":"icon-with-text","settings":{"layout":"horizontal",
   "icon_1":"heart","image_1":"shopify://shop_images/icono2.png","heading_1":"<strong>Acceso Inmediato</strong>",
   "icon_2":"return","image_2":"shopify://shop_images/icono1.png","heading_2":"100% Digital",
   "icon_3":"truck","image_3":"shopify://shop_images/1_icono.png","heading_3":"Plan 30 días"}},
 "tab_1":{"type":"collapsible_tab","settings":{"heading":"¿Cuándo recibiré Sigue contigo?","icon":"question_mark","page":"",
   "content":"<p>Una vez confirmado el pago, <strong>recibirás por email el enlace</strong> para <strong>descargar tus PDF</strong> y empezar <strong>a tu ritmo</strong>. Es un <strong>producto 100 % digital</strong>: no recibirás ningún envío físico.</p>"}},
 "tab_2":{"type":"collapsible_tab","settings":{"heading":"¿Sirve para la pérdida de un perro y de un gato?","icon":"question_mark","page":"",
   "content":"<p><strong>Sí.</strong> Está escrito para <strong>quien ha perdido a su perro o a su gato</strong>, tanto si la despedida fue repentina, tras una enfermedad o por eutanasia. Te acompaña <strong>a tu ritmo</strong>, sin prisas y sin juicios. <strong>No sustituye la ayuda de un profesional</strong> si la necesitas.</p>"}},
 "tab_3":{"type":"collapsible_tab","settings":{"heading":"¿Me ayuda a explicárselo a los niños?","icon":"question_mark","page":"",
   "content":"<p><strong>Sí.</strong> Incluye un capítulo para <strong>hablar de la pérdida con los niños</strong> según su edad y, en el pack, el cuento ilustrado <strong>«Cuando un amigo se va»</strong> para leer juntos. También encontrarás pautas para <strong>acompañar a las otras mascotas de la casa</strong>.</p>"}},
 "tab_4":{"type":"collapsible_tab","settings":{"heading":"¿Puedo regalarlo a alguien que ha perdido a su mascota?","icon":"question_mark","page":"",
   "content":"<p><strong>Sí</strong>, es un <strong>regalo delicado y útil</strong> para alguien que está pasando por este momento. Tras la compra recibes los PDF por email y <strong>puedes reenviárselos</strong> a esa persona cuando sientas que es el momento.</p>"}},
}
order=list(main_blocks)
main_settings={"enable_sticky_info":True,"color_scheme":"scheme-3","media_size":"medium","constrain_to_viewport":True,"media_fit":"contain","gallery_layout":"thumbnail","mobile_thumbnails":"hide","media_position":"left","image_zoom":"none","hide_variants":False,"enable_video_looping":False,"padding_top":0,"padding_bottom":24}
def iwt(img,text,height,width,layout):
  return {"type":"image-with-text","blocks":{"text":{"type":"text","settings":{"text":text,"text_style":"body"}}},"block_order":["text"],
   "name":"t:sections.image-with-text.presets.name","settings":{"image":img,"height":height,"desktop_image_width":width,"layout":layout,"image_behavior":"none","content_layout":"no-overlap","desktop_content_position":"middle","desktop_content_alignment":"left","mobile_content_alignment":"left","section_color_scheme":"scheme-1","color_scheme":"scheme-2","padding_top":20,"padding_bottom":20}}
S={
 "main":{"type":"main-product","blocks":main_blocks,"block_order":order,"settings":main_settings},
 "related-products":{"type":"related-products","disabled":True,"settings":{"heading":"You may also like","heading_size":"h2","products_to_show":4,"columns_desktop":4,"columns_mobile":"2","color_scheme":"scheme-1","image_ratio":"adapt","image_shape":"default","show_secondary_image":False,"show_vendor":False,"show_rating":False,"padding_top":36,"padding_bottom":68}},
 "image_with_text_pack":iwt("shopify://shop_images/Sigue_contigo_TREMDORA_vertical.gif",
   "<h2>UN PACK PARA ACOMPAÑARTE EN CADA PASO 🐾</h2><p><br/><strong>«Sigue contigo» es la guía principal: 57 páginas para comprender tu duelo, soltar la culpa y aprender a convivir con su ausencia, a tu ritmo.</strong></p><p><strong>El pack completo suma el «Diario del Oleaje», el plan «30 días contigo», «Su historia» para guardar sus recuerdos y el cuento ilustrado «Cuando un amigo se va» para los más pequeños de la casa.</strong></p>",
   "medium","medium","image_first"),
 "image_with_text_duelo":iwt("shopify://shop_images/sc-foto-recuerdo.jpg",
   "<h2><strong>TU DOLOR TIENE SENTIDO. NO ESTÁS EXAGERANDO 🐾</strong></h2><p><strong>Perder a tu perro o a tu gato es perder a un miembro de la familia. Es normal buscarle por casa, oír sus pasos o sentir culpa por lo que pudiste hacer distinto.</strong></p><p><strong>Sigue contigo te explica lo que estás viviendo con palabras sencillas y te propone pequeños ejercicios para que el dolor vaya encontrando su lugar, sin prisas.</strong></p><p><strong>Porque el amor que compartisteis no se va: se transforma 🐱🐶</strong></p>",
   "small","small","text_first"),
 "image_with_text_recuerdos":iwt("shopify://shop_images/sc-foto-historia.jpg",
   "<h2><strong>SU HISTORIA MERECE SER RECORDADA 🐾</strong></h2><p><strong>Con «Su historia» podrás reunir sus fotos, sus manías, sus lugares favoritos y todo lo que te enseñó, en un recuerdo que podrás guardar e imprimir.</strong></p><p><strong>Y con el «Diario del Oleaje» tendrás un espacio para escribir lo que sientes en los días buenos y en los días difíciles.</strong></p><p><strong>Porque recordarle con cariño también es una forma de seguir juntos.</strong></p>",
   "small","small","image_first"),
 "multicolumn_confianza":{"type":"multicolumn","blocks":{
   "c1":{"type":"column","settings":{"image":"shopify://shop_images/4_e4c4cd14-d391-46f3-84c0-4fce40383ffb.png","title":"ENTREGA INMEDIATA POR MAIL","text":"<p><strong>Recibe tus PDF tras confirmarse el pago</strong></p>","link_label":"","link":""}},
   "c2":{"type":"column","settings":{"image":"shopify://shop_images/LOGO2.png","title":"PAGO SEGURO","text":"<p><strong>Compra protegida a través de Shopify</strong></p>","link_label":"","link":""}},
   "c3":{"type":"column","settings":{"image":"shopify://shop_images/logo6.png","title":"A TU RITMO","text":"<p><strong>Guarda tus PDF y consúltalos cuando lo necesites</strong></p>","link_label":"","link":""}}},
   "block_order":["c1","c2","c3"],"name":"t:sections.multicolumn.presets.name",
   "settings":{"title":"","heading_size":"h1","image_width":"third","image_ratio":"square","button_label":"","button_link":"","columns_desktop":3,"column_alignment":"center","background_style":"primary","color_scheme":"scheme-2","columns_mobile":"1","swipe_on_mobile":True,"padding_top":36,"padding_bottom":36}},
 "collapsible_content_faq":{"type":"collapsible-content","blocks":{
   "r1":{"type":"collapsible_row","settings":{"heading":"¿Qué incluye \"Sigue contigo\"?","icon":"check_mark","page":"","row_content":"<p><strong>Solo eBook:</strong> la guía <strong>«Sigue contigo»</strong> (57 páginas) y, de regalo, el cuento <strong>«Cuando un amigo se va»</strong>. <strong>Pack completo:</strong> además, el <strong>«Diario del Oleaje»</strong>, el plan <strong>«30 días contigo»</strong>, <strong>«Su historia»</strong> y la <strong>Frecuencia de consuelo</strong>. Los libros, en formato PDF.</p>"}},
   "r2":{"type":"collapsible_row","settings":{"heading":"¿Por dónde empiezo?","icon":"check_mark","page":"","row_content":"<p><strong>Empieza por la guía</strong> para entender lo que sientes. Después, el <strong>plan de 30 días</strong> te propone un pequeño paso diario y el <strong>diario</strong> te da un espacio para escribir. <strong>No hay un orden obligatorio: avanza a tu ritmo.</strong></p>"}},
   "r3":{"type":"collapsible_row","settings":{"heading":"¿Y si la despedida fue por eutanasia?","icon":"check_mark","page":"","row_content":"<p>La guía dedica un espacio a <strong>la decisión de la eutanasia y la culpa</strong> que a menudo deja. Te ayuda a mirarla <strong>con más compasión hacia ti</strong>, como el último acto de cuidado que fue.</p>"}},
   "r4":{"type":"collapsible_row","settings":{"heading":"¿Cómo recibo el contenido después de comprar?","icon":"check_mark","page":"","row_content":"<p>Tras <strong>confirmarse el pago</strong>, <strong>recibirás por email</strong> el enlace para <strong>descargar tus PDF</strong>. Guárdalos en tu dispositivo para consultarlos cuando quieras. <strong>Es un producto digital: no recibirás un envío físico.</strong></p>"}}},
   "block_order":["r1","r2","r3","r4"],"name":"t:sections.collapsible_content.presets.name",
   "settings":{"caption":"","heading":"Preguntas frecuentes","heading_size":"h2","heading_alignment":"center","layout":"row","container_color_scheme":"scheme-3","color_scheme":"scheme-1","open_first_collapsible_row":False,"image_ratio":"adapt","desktop_layout":"image_second","padding_top":36,"padding_bottom":36}},
 "apps_judgeme":{"type":"apps","blocks":{"judge_me_reviews_featured_carousel":{"type":"shopify://apps/judge-me-reviews/blocks/featured_carousel/61ccd3b1-a9f2-4160-9fe9-4fec8413e5d8","settings":{"maxwidth":1080}}},"block_order":["judge_me_reviews_featured_carousel"],"settings":{"include_margins":True}},
}
out={"sections":S,"order":list(S)}
open("product.sigue-contigo.json","w").write(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
