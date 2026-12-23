categories:: [[Queries]]
tags:: #queries, #wiki
description:: LLM-Wiki 條目總覽與常青條目視圖（取代 Obsidian Wiki.base）

- # 🧠 LLM-Wiki 知識百科總覽
	- ## 全部 Wiki 條目（依更新日期降冪）
		- #+BEGIN_QUERY
		  {:title [:h4 "All Wiki"]
		   :query [:find (pull ?p [*])
		           :where
		           [?p :block/name ?name]
		           [(clojure.string/starts-with? ?name "wiki/")]
		           [(not= ?name "wiki/index")]
		           [(not= ?name "wiki/log")]]
		   :result-transform (fn [result]
		                       (sort-by (fn [p] (str (get-in p [:block/properties :updated])))
		                                #(compare %2 %1)
		                                result))
		   :table-view? true}
		  #+END_QUERY
	- ## 🌲 常青 Wiki 條目
		- #+BEGIN_QUERY
		  {:title [:h4 "Evergreen Wiki (🌲)"]
		   :query [:find (pull ?p [*])
		           :where
		           [?p :block/name ?name]
		           [(clojure.string/starts-with? ?name "wiki/")]
		           [?p :block/properties ?props]
		           [(get ?props :status) ?st]
		           [(= ?st "🌲")]]
		   :table-view? true}
		  #+END_QUERY
