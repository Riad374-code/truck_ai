package traffic_calc

import (
	"encoding/json"
	"net/http"
)

const URL_local = "http://localhost:8081"

var client http.Client

func GetRequest() []Location {
	var locations []Location
	req, err := http.NewRequest("GET", URL_local, nil)
	if err != nil {
		return []Location{}
	}
	resp, err := client.Do(req)
	if err != nil {
		return []Location{}
	}
	defer resp.Body.Close()
	err = json.NewDecoder(resp.Body).Decode(&locations)
	if err != nil {
		return []Location{}
	}
	return locations
}

func ReturnResponse() {

	locations := GetRequest()
	if len(locations) < 2 {
		panic("need at least 2 locations")
	}

	routeresponse, err := GetRoute(locations[0], locations[1])
	if err != nil {
		panic(err)
	}
	println("Length in meters:", routeresponse.LengthInMeters)
	println("Travel time in seconds:", routeresponse.TravelTimeInSeconds)
	println("Traffic delay in seconds:", routeresponse.TrafficDelayInSeconds)

}
