categories:: [[Queries]]
tags:: #queries, #people
description:: 人物清單總覽查詢（取代 Obsidian People.base）

- # 👤 人物與人脈總覽（People）
	- #+BEGIN_QUERY
	  {:title [:h4 "所有人物頁面"]
	   :query [:find (pull ?p [*])
	           :where
	           [?p :block/properties ?props]
	           [(get ?props :categories) ?cats]
	           [(contains? ?cats "People")]]
	   :result-transform (fn [result]
	                       (sort-by (fn [p] (str (get-in p [:block/properties :last])))
	                                #(compare %2 %1)
	                                result))
	   :table-view? true}
	  #+END_QUERY
