categories:: [[Queries]]
tags:: #contact, #queries
description:: 人脈名片常用 Logseq Queries 查詢片段（可自由複製嵌入各分類、地區或專長頁面）

- # 人脈名片查詢集（Logseq Queries）
- ## 1. 全部名片（Simple Query，點擊右上角切換表格檢視）
	- {{query (and (page-tags [[contact]]) (not (page-tags [[moc]])) (not (page-tags [[queries]])))}}
- ## 2. 依當前分類／地區／專長頁自動篩選（貼入任意分類頁如 `[[廠商服務]]`、`[[台北]]`）
	- #+BEGIN_QUERY
	  {:title [:h4 "相關人脈名片"]
	   :query [:find (pull ?p [*])
	           :in $ ?current-page
	           :where
	           [?p :block/properties ?props]
	           [?p :block/tags ?t]
	           [?t :block/name "contact"]
	           [?cp :block/name ?current-page]
	           (or [?p :block/refs ?cp]
	               [(get ?props :type) ?val]
	               [(get ?props :loc) ?val]
	               [(get ?props :topics) ?val])]
	   :inputs [:current-page]
	   :table-view? true}
	  #+END_QUERY
- ## 3. 近期見面（依 `last` 屬性降冪取前 30 筆）
	- #+BEGIN_QUERY
	  {:title [:h4 "近期見面（前 30 筆）"]
	   :query [:find (pull ?p [*])
	           :where
	           [?p :block/name ?name]
	           [(clojure.string/starts-with? ?name "02領域/人脈名片/")]
	           [(not (clojure.string/includes? ?name "00人脈名片總覽"))]]
	   :result-transform (fn [result]
	                       (->> result
	                            (sort-by (fn [p] (str (get-in p [:block/properties :last])))
	                                     #(compare %2 %1))
	                            (take 30)))
	   :table-view? true}
	  #+END_QUERY
- ## 4. 依介紹人追蹤
	- #+BEGIN_QUERY
	  {:title [:h4 "有介紹人脈絡之聯絡人"]
	   :query [:find (pull ?p [*])
	           :where
	           [?p :block/name ?name]
	           [(clojure.string/starts-with? ?name "02領域/人脈名片/")]
	           [?p :block/properties ?props]
	           [(get ?props :introduced-by) ?intro]
	           [(not (empty? ?intro))]]
	   :table-view? true}
	  #+END_QUERY
