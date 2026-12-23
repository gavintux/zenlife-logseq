categories:: [[Queries]]
tags:: #queries, #places
description:: 地點、景點與餐廳口袋名單查詢（取代 Obsidian Map.base）

- # 📍 地點與餐廳口袋名單（Places & Restaurants）
	- #+BEGIN_QUERY
	  {:title [:h4 "所有地點與餐廳"]
	   :query [:find (pull ?p [*])
	           :where
	           [?p :block/properties ?props]
	           [(get ?props :categories) ?cats]
	           [(contains? ?cats "Places")]]
	   :table-view? true}
	  #+END_QUERY
	- ## 餐廳口袋名單
		- {{query (and (page-tags [[restaurants]]) (not (page-property :template)))}}
