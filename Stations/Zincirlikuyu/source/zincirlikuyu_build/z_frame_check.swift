import MapKit
let o=CLLocationCoordinate2D(latitude:41.0674,longitude:28.98),p=CLLocationCoordinate2D(latitude:41.066210588,longitude:29.013606645)
let m0=MKMapPoint(o),m=MKMapPoint(p),k=MKMetersPerMapPointAtLatitude(o.latitude)
print("MPP",k,"O scene",(m.x-m0.x)*k,(m.y-m0.y)*k)
