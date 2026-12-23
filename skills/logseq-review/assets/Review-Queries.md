categories:: [[Journal]]
tags:: #review, #moc
description:: 日／週／月復盤總覽儀表板（Logseq Queries，取代 Obsidian Review.base）

- # 📊 週期復盤總覽（Review Dashboard）
- ## 📅 每日復盤（最新在前）
	- #+BEGIN_QUERY
	  {:title [:h4 "每日復盤紀錄"]
	   :query [:find (pull ?p [*])
	           :where
	           [?p :block/tags ?t]
	           [?t :block/name "review/daily"]
	           [?p :block/properties ?props]
	           [(get ?props :type) ?type]
	           [(contains? ?type "Daily Reviews")]]
	   :result-transform (fn [result]
	                       (sort-by (fn [p] (str (get-in p [:block/properties :created])))
	                                #(compare %2 %1)
	                                result))
	   :table-view? true}
	  #+END_QUERY
- ## 📈 每週復盤
	- {{query (and (page-tags [[review/weekly]]) (not (page-property :template)))}}
- ## 🗓️ 每月復盤
	- {{query (and (page-tags [[review/monthly]]) (not (page-property :template)))}}
- ## ✍️ 尚未填寫直心留白（status = in-progress）
	- {{query (and (page-property :status "in-progress") (or (page-tags [[review/daily]]) (page-tags [[review/weekly]]) (page-tags [[review/monthly]])))}}
