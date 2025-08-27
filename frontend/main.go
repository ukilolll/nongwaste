package main

import (
	"log"
	"net/http"
	"os"
)

func main() {
	r := http.NewServeMux()
	r.HandleFunc("/",func(w http.ResponseWriter, r *http.Request) {
		println("how")
		http.ServeFile(w,r,"index.html")
	})

	port := os.Getenv("PORT")
	if port == "" {
		port = "3000"
	}

	err := http.ListenAndServe(":"+port,r)
	if err != nil {
		log.Panic(err)
	}
}