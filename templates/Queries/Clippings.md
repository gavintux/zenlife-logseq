categories:: [[Queries]]
tags:: #queries, #clippings
description:: 網頁剪藏清單查詢（取代 Obsidian Clippings.base）

- # 🌐 網頁剪藏總覽（Clippings）
	- #+BEGIN_QUERY
	  {:title [:h4 "全部網頁剪藏"]
	   :query [:find (pull ?p [*])
	           :where
	           [?p :block/properties ?props]
	           [(get ?props :categories) ?cats]
	           [(contains? ?cats "Clippings")]]
	   :result-transform (fn [result]
	                       (sort-by (fn [p] (str (get-in p [:block/properties :created])))
	                                #(compare %2 %1)
	                                result))
	   :table-view? true}
	  #+END_QUERY
