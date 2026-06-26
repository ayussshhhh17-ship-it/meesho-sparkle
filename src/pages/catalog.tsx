import { useQuery } from "@tanstack/react-query";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Package, Star, Calendar } from "lucide-react";
import { getCatalog, CatalogEntry } from "@/lib/api";
import { format } from "date-fns";

export default function Catalog() {
  const { data: catalog = [], isLoading } = useQuery<CatalogEntry[]>({
    queryKey: ['catalog'],
    queryFn: getCatalog
  });

  if (isLoading) {
    return (
      <div className="flex h-[400px] items-center justify-center">
        <div className="w-8 h-8 border-4 border-primary border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Product Catalog</h1>
        <p className="text-muted-foreground">
          Manage your product inventory and best-performing images
        </p>
      </div>

      {catalog.length === 0 ? (
        <Card>
          <CardContent className="p-12 text-center">
            <Package className="w-16 h-16 text-muted-foreground mx-auto mb-4" />
            <h3 className="text-xl font-semibold mb-2">No Products Found</h3>
            <p className="text-muted-foreground">
              Run some products through the Image Assistant to see them appear in your catalog.
            </p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {catalog.map((product) => (
            <Card key={product.product_id} className="overflow-hidden flex flex-col">
              <div className="aspect-square bg-muted relative">
                {product.image ? (
                  <img 
                    src={`/api/out/${product.image.split(/[/\\]/).pop()}`} 
                    alt={product.product_id} 
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <div className="w-full h-full flex items-center justify-center">
                    <Package className="w-12 h-12 text-muted-foreground" />
                  </div>
                )}
                <div className="absolute top-2 right-2 flex gap-1">
                  <Badge variant="secondary" className="bg-background/80 backdrop-blur-sm">
                    {product.category}
                  </Badge>
                </div>
              </div>
              
              <CardContent className="p-4 flex-1 flex flex-col">
                <div className="mb-2">
                  <h3 className="font-semibold text-lg truncate" title={product.product_id}>
                    {product.product_id}
                  </h3>
                </div>
                
                <div className="mt-auto space-y-2">
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-muted-foreground flex items-center gap-1">
                      <Star className="w-4 h-4 text-yellow-500 fill-yellow-500" />
                      Final Score
                    </span>
                    <span className="font-semibold">{(product.score * 100).toFixed(0)}%</span>
                  </div>
                  
                  <div className="flex items-center justify-between text-xs text-muted-foreground pt-2 border-t">
                    <span className="flex items-center gap-1">
                      <Calendar className="w-3 h-3" />
                      Updated
                    </span>
                    <span>{format(new Date(product.last_updated), 'MMM dd, yyyy')}</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}