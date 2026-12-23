categories:: [[Queries]]
tags:: #queries, #zettelkasten
description:: 卡片盒筆記總覽查詢（取代 Obsidian Zettelkasten.base）

- # 🗂️ 卡片盒筆記總覽（Zettelkasten）
	- #+BEGIN_QUERY
	  {:title [:h4 "所有卡片盒筆記"]
	   :query [:find (pull ?p [*])
	           :where
	           [?p :block/tags ?t]
	           [?t :block/name "zettelkasten"]]
	   :result-transform (fn [result]
	                       (sort-by (fn [p] (str (get-in p [:block/properties :created])))
	                                #(compare %2 %1)
	                                result))
	   :table-view? true}
	  #+END_QUERY
